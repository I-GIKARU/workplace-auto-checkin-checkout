from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import get_db, engine
from models import User, AttendanceRecord, Geofence, Notification, Holiday, RandomCheckIn, LeaveRequest, LeaveBalance, Base
from schemas import (UserCreate, UserLogin, UserResponse, ClockInOut, AttendanceResponse, 
                    GeofenceCreate, NotificationResponse, HolidayCreate, HolidayResponse, 
                    RandomCheckInResponse, LeaveRequestCreate, LeaveRequestResponse, 
                    LeaveBalanceResponse, LeaveApproval)
from auth import get_current_user, verify_password, get_password_hash, create_access_token
from utils import is_within_geofence, create_notification, is_late_arrival, is_early_departure
import datetime
from typing import List
import random

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AWMP Backend", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/register", response_model=UserResponse)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        hashed_password=hashed_password,
        full_name=user.full_name,
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.post("/api/login")
async def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_access_token({"sub": str(db_user.id)})
    return {"access_token": token, "token_type": "bearer", "user": db_user}

@app.post("/api/clock-in")
async def clock_in(data: ClockInOut, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    from utils import get_eat_now, is_weekend_or_holiday, is_late_arrival
    
    # Check if today is a weekend or holiday
    now_eat = get_eat_now()
    if is_weekend_or_holiday(now_eat, db):
        raise HTTPException(status_code=400, detail="Cannot clock in on weekends or holidays")
    
    # Check if already clocked in today
    today = now_eat.date()
    existing = db.query(AttendanceRecord).filter(
        AttendanceRecord.user_id == current_user.id,
        AttendanceRecord.clock_in >= today,
        AttendanceRecord.clock_out.is_(None)
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Already clocked in")
    
    # Validate geofence
    is_valid = is_within_geofence(data.latitude, data.longitude, db)
    
    clock_in_time = now_eat
    record = AttendanceRecord(
        user_id=current_user.id,
        clock_in=clock_in_time,
        latitude=data.latitude,
        longitude=data.longitude,
        is_valid=is_valid
    )
    db.add(record)
    
    # Check for late arrival with detailed status
    late_status = is_late_arrival(clock_in_time)
    if late_status["is_late"]:
        admins = db.query(User).filter(User.role == "admin").all()
        for admin in admins:
            create_notification(
                db, admin.id, 
                f"{current_user.full_name} arrived {late_status['minutes_late']} minutes late at {clock_in_time.strftime('%H:%M')} EAT",
                "late_arrival"
            )
    elif late_status["status"] == "grace_period":
        # Log grace period arrival but don't alert admin
        print(f"Grace period arrival: {current_user.full_name} - {late_status['minutes_late']} minutes")
    
    db.commit()
    return {
        "message": "Clocked in successfully", 
        "is_valid": is_valid,
        "time_eat": clock_in_time.strftime("%H:%M EAT"),
        "status": late_status["status"]
    }

@app.post("/api/clock-out")
async def clock_out(data: ClockInOut, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    from utils import get_eat_now, is_early_departure, calculate_work_hours
    import pytz
    
    record = db.query(AttendanceRecord).filter(
        AttendanceRecord.user_id == current_user.id,
        AttendanceRecord.clock_out.is_(None)
    ).first()
    
    if not record:
        raise HTTPException(status_code=400, detail="No active clock-in found")
    
    clock_out_time = get_eat_now()
    record.clock_out = clock_out_time
    
    # Ensure clock_in is timezone-aware for calculations
    clock_in_aware = record.clock_in
    if clock_in_aware.tzinfo is None:
        clock_in_aware = pytz.UTC.localize(clock_in_aware)
    
    # Calculate work hours
    work_stats = calculate_work_hours(clock_in_aware, clock_out_time, record.break_start, record.break_end)
    
    # Check for early departure with detailed status
    departure_status = is_early_departure(clock_out_time)
    if departure_status["is_early"]:
        admins = db.query(User).filter(User.role == "admin").all()
        for admin in admins:
            create_notification(
                db, admin.id,
                f"{current_user.full_name} left {departure_status['minutes_difference']} minutes early at {clock_out_time.strftime('%H:%M')} EAT",
                "early_departure"
            )
    elif departure_status["status"] == "overtime":
        # Log overtime but don't alert (could be positive)
        print(f"Overtime work: {current_user.full_name} - {departure_status['minutes_difference']} minutes")
    
    db.commit()
    return {
        "message": "Clocked out successfully",
        "time_eat": clock_out_time.strftime("%H:%M EAT"),
        "total_hours": work_stats["total_hours"],
        "status": departure_status["status"]
    }

@app.post("/api/check-auto-attendance")
async def check_auto_attendance(data: ClockInOut, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Check and automatically manage clock-in/out based on location and time"""
    from utils import get_eat_now, should_auto_clock_in, should_auto_clock_out, is_late_arrival, is_early_departure, calculate_work_hours
    import pytz
    
    now_eat = get_eat_now()
    user_location = (data.latitude, data.longitude)
    
    # Check if user has active attendance record
    active_record = db.query(AttendanceRecord).filter(
        AttendanceRecord.user_id == current_user.id,
        AttendanceRecord.clock_out.is_(None)
    ).first()
    
    if not active_record:
        # Check if should auto clock-in
        clock_in_check = should_auto_clock_in(now_eat, user_location, db)
        if clock_in_check["should_clock_in"]:
            # Auto clock-in
            record = AttendanceRecord(
                user_id=current_user.id,
                clock_in=now_eat,
                latitude=data.latitude,
                longitude=data.longitude,
                is_valid=True
            )
            db.add(record)
            
            # Check for late arrival
            late_status = is_late_arrival(now_eat)
            if late_status["is_late"]:
                admins = db.query(User).filter(User.role == "admin").all()
                for admin in admins:
                    create_notification(
                        db, admin.id,
                        f"{current_user.full_name} auto-clocked in late: {late_status['minutes_late']} minutes",
                        "auto_late_arrival"
                    )
            
            db.commit()
            return {
                "action": "auto_clock_in",
                "message": clock_in_check["message"],
                "time_eat": now_eat.strftime("%H:%M EAT"),
                "status": late_status["status"]
            }
        else:
            return {"action": "none", "message": clock_in_check["reason"]}
    
    else:
        # Check if should auto clock-out
        clock_out_check = should_auto_clock_out(now_eat, user_location, active_record.clock_in, db)
        if clock_out_check["should_clock_out"]:
            # Auto clock-out
            active_record.clock_out = now_eat
            
            # Calculate work hours
            clock_in_aware = active_record.clock_in
            if clock_in_aware.tzinfo is None:
                clock_in_aware = pytz.UTC.localize(clock_in_aware)
            work_stats = calculate_work_hours(clock_in_aware, now_eat, active_record.break_start, active_record.break_end)
            
            # Check for early departure
            departure_status = is_early_departure(now_eat)
            if departure_status["is_early"]:
                admins = db.query(User).filter(User.role == "admin").all()
                for admin in admins:
                    create_notification(
                        db, admin.id,
                        f"{current_user.full_name} auto-clocked out early: {departure_status['minutes_difference']} minutes",
                        "auto_early_departure"
                    )
            
            db.commit()
            return {
                "action": "auto_clock_out",
                "message": clock_out_check["message"],
                "time_eat": now_eat.strftime("%H:%M EAT"),
                "total_hours": work_stats["total_hours"],
                "status": departure_status["status"]
            }
        else:
            return {"action": "none", "message": "No auto clock-out needed"}

@app.get("/api/break-status")
async def get_break_status(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get current break status with countdown timer"""
    from utils import get_eat_now, get_current_break_status
    
    now_eat = get_eat_now()
    break_status = get_current_break_status(now_eat)
    
    # Check if user is actually on break
    record = db.query(AttendanceRecord).filter(
        AttendanceRecord.user_id == current_user.id,
        AttendanceRecord.clock_out.is_(None)
    ).first()
    
    user_on_break = False
    if record and record.break_start and not record.break_end:
        user_on_break = True
    
    return {
        "current_time_eat": now_eat.strftime("%H:%M EAT"),
        "user_on_break": user_on_break,
        **break_status
    }

@app.post("/api/check-auto-breaks")
async def check_auto_breaks(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Check and automatically manage breaks based on EAT schedule"""
    from utils import get_eat_now, should_auto_start_break
    from datetime import time
    import pytz
    
    # Get active attendance record
    record = db.query(AttendanceRecord).filter(
        AttendanceRecord.user_id == current_user.id,
        AttendanceRecord.clock_out.is_(None)
    ).first()
    
    if not record:
        return {"message": "No active clock-in found"}
    
    now_eat = get_eat_now()
    
    # Check if currently on break
    if record.break_start and not record.break_end:
        # Auto-end break based on time (tea at 11:00 AM, lunch at 2:00 PM)
        current_time = now_eat.astimezone(pytz.timezone('Africa/Nairobi')).time()
        break_start_time = record.break_start.astimezone(pytz.timezone('Africa/Nairobi')).time()
        
        # End tea break at 11:00 AM
        if time(10, 30) <= break_start_time <= time(11, 0) and current_time >= time(11, 0):
            record.break_end = now_eat
            db.commit()
            return {
                "action": "break_ended",
                "break_type": "tea",
                "message": "Tea break ended automatically",
                "time_eat": now_eat.strftime("%H:%M EAT")
            }
        
        # End lunch break at 2:00 PM
        if time(12, 0) <= break_start_time <= time(14, 0) and current_time >= time(14, 0):
            record.break_end = now_eat
            db.commit()
            return {
                "action": "break_ended", 
                "break_type": "lunch",
                "message": "Lunch break ended automatically",
                "time_eat": now_eat.strftime("%H:%M EAT")
            }
        
        return {"message": "Currently on break", "status": "on_break"}
    
    # Check if break should auto-start
    start_check = should_auto_start_break(now_eat, record.break_start)
    if start_check["should_start"]:
        record.break_start = now_eat
        record.break_end = None
        db.commit()
        return {
            "action": "break_started",
            "break_type": start_check["break_type"],
            "message": start_check["message"],
            "time_eat": now_eat.strftime("%H:%M EAT")
        }
    
    return {
        "message": "No break action needed",
        "current_time_eat": now_eat.strftime("%H:%M EAT")
    }

@app.post("/api/break-end")
async def end_break(data: ClockInOut, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    from utils import get_eat_now
    import pytz
    
    record = db.query(AttendanceRecord).filter(
        AttendanceRecord.user_id == current_user.id,
        AttendanceRecord.clock_out.is_(None)
    ).first()
    
    if not record or not record.break_start:
        raise HTTPException(status_code=400, detail="No active break found")
    
    if record.break_end:
        raise HTTPException(status_code=400, detail="Break already ended")
    
    now_eat = get_eat_now()
    record.break_end = now_eat
    
    # Calculate break duration
    break_duration = (now_eat - record.break_start).total_seconds() / 60
    
    # Determine break type based on start time
    break_start_eat = record.break_start.astimezone(pytz.timezone('Africa/Nairobi'))
    start_time = break_start_eat.time()
    
    if time(10, 30) <= start_time <= time(11, 0):
        break_type = "tea"
        max_duration = 30  # 30 minutes for tea
    elif time(12, 0) <= start_time <= time(14, 0):
        break_type = "lunch"
        max_duration = 120  # 2 hours for lunch
    else:
        break_type = "break"
        max_duration = 60
    
    # Check if break was too long
    if break_duration > max_duration:
        admins = db.query(User).filter(User.role == "admin").all()
        for admin in admins:
            create_notification(
                db, admin.id,
                f"{current_user.full_name} took extended {break_type} break: {int(break_duration)} minutes",
                "extended_break"
            )
    
    db.commit()
    return {
        "message": f"{break_type.title()} break ended",
        "break_type": break_type,
        "duration_minutes": int(break_duration),
        "time_eat": now_eat.strftime("%H:%M EAT")
    }

@app.post("/api/random-checkin")
async def random_checkin(data: ClockInOut, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    is_valid = is_within_geofence(data.latitude, data.longitude, db)
    
    checkin = RandomCheckIn(
        user_id=current_user.id,
        latitude=data.latitude,
        longitude=data.longitude,
        timestamp=datetime.datetime.utcnow(),
        is_valid=is_valid
    )
    db.add(checkin)
    db.commit()
    
    return {"message": "Random check-in recorded", "is_valid": is_valid}

@app.get("/api/attendance/today", response_model=List[AttendanceResponse])
async def get_today_attendance(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    today = datetime.date.today()
    records = db.query(AttendanceRecord).filter(
        AttendanceRecord.user_id == current_user.id,
        AttendanceRecord.clock_in >= today
    ).all()
    return records

@app.get("/api/attendance/history", response_model=List[AttendanceResponse])
async def get_attendance_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    records = db.query(AttendanceRecord).filter(
        AttendanceRecord.user_id == current_user.id
    ).order_by(AttendanceRecord.clock_in.desc()).limit(30).all()
    return records

@app.get("/api/notifications", response_model=List[NotificationResponse])
async def get_notifications(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    notifications = db.query(Notification).filter(
        Notification.user_id == current_user.id
    ).order_by(Notification.created_at.desc()).limit(20).all()
    return notifications

@app.get("/api/holidays", response_model=List[HolidayResponse])
async def get_holidays(db: Session = Depends(get_db)):
    holidays = db.query(Holiday).filter(Holiday.is_active == True).all()
    return holidays

# Admin endpoints
@app.post("/api/admin/geofence")
async def create_geofence(geofence: GeofenceCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    db_geofence = Geofence(**geofence.dict())
    db.add(db_geofence)
    db.commit()
    return {"message": "Geofence created successfully"}

@app.post("/api/admin/holiday")
async def create_holiday(holiday: HolidayCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    db_holiday = Holiday(
        name=holiday.name,
        date=holiday.date,
        created_at=datetime.datetime.utcnow()
    )
    db.add(db_holiday)
    db.commit()
    return {"message": "Holiday created successfully"}

@app.delete("/api/admin/holiday/{holiday_id}")
async def delete_holiday(holiday_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    holiday = db.query(Holiday).filter(Holiday.id == holiday_id).first()
    if not holiday:
        raise HTTPException(status_code=404, detail="Holiday not found")
    
    holiday.is_active = False
    db.commit()
    return {"message": "Holiday deleted successfully"}

@app.post("/api/admin/trigger-random-checkin")
async def trigger_random_checkin(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    # Get all active employees
    employees = db.query(User).filter(User.role == "employee", User.is_active == True).all()
    
    # Send notification to random subset (30% of employees)
    selected_count = max(1, len(employees) // 3)
    selected_employees = random.sample(employees, min(selected_count, len(employees)))
    
    for employee in selected_employees:
        create_notification(
            db, employee.id,
            "Random check-in required. Please submit your current location.",
            "random_checkin"
        )
    
    db.commit()
    return {"message": f"Random check-in triggered for {len(selected_employees)} employees"}

@app.get("/api/admin/dashboard")
async def admin_dashboard(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    today = datetime.date.today()
    
    # Get today's attendance
    today_records = db.query(AttendanceRecord).filter(
        AttendanceRecord.clock_in >= today
    ).all()
    
    # Get all employees
    total_employees = db.query(User).filter(User.role == "employee").count()
    
    # Calculate stats
    clocked_in = len([r for r in today_records if r.clock_out is None])
    completed_shifts = len([r for r in today_records if r.clock_out is not None])
    on_break = len([r for r in today_records if r.break_start and not r.break_end])
    
    return {
        "total_employees": total_employees,
        "clocked_in": clocked_in,
        "completed_shifts": completed_shifts,
        "on_break": on_break,
        "records": today_records
    }

@app.get("/api/admin/employees", response_model=List[UserResponse])
async def get_employees(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    employees = db.query(User).filter(User.role == "employee").all()
    return employees

@app.get("/api/admin/random-checkins", response_model=List[RandomCheckInResponse])
async def get_random_checkins(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    checkins = db.query(RandomCheckIn).order_by(RandomCheckIn.timestamp.desc()).limit(50).all()
    return checkins

# Phase 3: Leave Management Endpoints
@app.post("/api/leave-request")
async def create_leave_request(request: LeaveRequestCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    leave_request = LeaveRequest(
        user_id=current_user.id,
        leave_type=request.leave_type,
        start_date=request.start_date,
        end_date=request.end_date,
        reason=request.reason,
        created_at=datetime.datetime.utcnow()
    )
    db.add(leave_request)
    
    # Notify admins
    admins = db.query(User).filter(User.role == "admin").all()
    for admin in admins:
        create_notification(
            db, admin.id,
            f"New leave request from {current_user.full_name} ({request.leave_type.value})",
            "leave_request"
        )
    
    db.commit()
    return {"message": "Leave request submitted successfully"}

@app.get("/api/leave-requests", response_model=List[LeaveRequestResponse])
async def get_leave_requests(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    requests = db.query(LeaveRequest).filter(LeaveRequest.user_id == current_user.id).all()
    return requests

@app.get("/api/leave-balance", response_model=LeaveBalanceResponse)
async def get_leave_balance(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    current_year = datetime.datetime.now().year
    balance = db.query(LeaveBalance).filter(
        LeaveBalance.user_id == current_user.id,
        LeaveBalance.year == current_year
    ).first()
    
    if not balance:
        balance = LeaveBalance(
            user_id=current_user.id,
            year=current_year
        )
        db.add(balance)
        db.commit()
        db.refresh(balance)
    
    return balance

@app.get("/api/admin/leave-requests", response_model=List[LeaveRequestResponse])
async def get_all_leave_requests(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    requests = db.query(LeaveRequest).order_by(LeaveRequest.created_at.desc()).all()
    return requests

@app.put("/api/admin/leave-request/{request_id}")
async def approve_leave_request(request_id: int, approval: LeaveApproval, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    
    leave_request = db.query(LeaveRequest).filter(LeaveRequest.id == request_id).first()
    if not leave_request:
        raise HTTPException(status_code=404, detail="Leave request not found")
    
    leave_request.status = approval.status
    leave_request.approved_by = current_user.id
    leave_request.approved_at = datetime.datetime.utcnow()
    
    # Notify employee
    create_notification(
        db, leave_request.user_id,
        f"Your leave request has been {approval.status.value}",
        "leave_approval"
    )
    
    db.commit()
    return {"message": f"Leave request {approval.status.value} successfully"}
