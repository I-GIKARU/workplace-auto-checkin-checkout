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
    # Check if today is a holiday
    today = datetime.date.today()
    holiday = db.query(Holiday).filter(Holiday.date == today, Holiday.is_active == True).first()
    if holiday:
        raise HTTPException(status_code=400, detail=f"Cannot clock in on holiday: {holiday.name}")
    
    # Check if already clocked in today
    existing = db.query(AttendanceRecord).filter(
        AttendanceRecord.user_id == current_user.id,
        AttendanceRecord.clock_in >= today,
        AttendanceRecord.clock_out.is_(None)
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Already clocked in")
    
    # Validate geofence
    is_valid = is_within_geofence(data.latitude, data.longitude, db)
    
    clock_in_time = datetime.datetime.utcnow()
    record = AttendanceRecord(
        user_id=current_user.id,
        clock_in=clock_in_time,
        latitude=data.latitude,
        longitude=data.longitude,
        is_valid=is_valid
    )
    db.add(record)
    
    # Check for late arrival and notify admins
    if is_late_arrival(clock_in_time):
        admins = db.query(User).filter(User.role == "admin").all()
        for admin in admins:
            create_notification(
                db, admin.id, 
                f"{current_user.full_name} arrived late at {clock_in_time.strftime('%H:%M')}",
                "late_arrival"
            )
    
    db.commit()
    return {"message": "Clocked in successfully", "is_valid": is_valid}

@app.post("/api/clock-out")
async def clock_out(data: ClockInOut, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    record = db.query(AttendanceRecord).filter(
        AttendanceRecord.user_id == current_user.id,
        AttendanceRecord.clock_out.is_(None)
    ).first()
    
    if not record:
        raise HTTPException(status_code=400, detail="No active clock-in found")
    
    clock_out_time = datetime.datetime.utcnow()
    record.clock_out = clock_out_time
    
    # Check for early departure and notify admins
    if is_early_departure(clock_out_time):
        admins = db.query(User).filter(User.role == "admin").all()
        for admin in admins:
            create_notification(
                db, admin.id,
                f"{current_user.full_name} left early at {clock_out_time.strftime('%H:%M')}",
                "early_departure"
            )
    
    db.commit()
    return {"message": "Clocked out successfully"}

@app.post("/api/break-start")
async def start_break(data: ClockInOut, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    record = db.query(AttendanceRecord).filter(
        AttendanceRecord.user_id == current_user.id,
        AttendanceRecord.clock_out.is_(None)
    ).first()
    
    if not record:
        raise HTTPException(status_code=400, detail="No active clock-in found")
    
    if record.break_start and not record.break_end:
        raise HTTPException(status_code=400, detail="Break already started")
    
    record.break_start = datetime.datetime.utcnow()
    db.commit()
    return {"message": "Break started"}

@app.post("/api/break-end")
async def end_break(data: ClockInOut, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    record = db.query(AttendanceRecord).filter(
        AttendanceRecord.user_id == current_user.id,
        AttendanceRecord.clock_out.is_(None)
    ).first()
    
    if not record or not record.break_start:
        raise HTTPException(status_code=400, detail="No active break found")
    
    if record.break_end:
        raise HTTPException(status_code=400, detail="Break already ended")
    
    record.break_end = datetime.datetime.utcnow()
    db.commit()
    return {"message": "Break ended"}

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
