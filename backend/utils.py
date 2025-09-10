import math
from datetime import datetime, time, timedelta
import pytz
from sqlalchemy.orm import Session
from models import Geofence, Notification

# EAT timezone
EAT = pytz.timezone('Africa/Nairobi')

# Work schedule configuration
WORK_START_TIME = time(8, 0)  # 8:00 AM
WORK_END_TIME = time(17, 0)   # 5:00 PM
GRACE_PERIOD_MINUTES = 15     # 15 minutes grace period

# Break schedules
TEA_BREAK_START = time(10, 30)  # 10:30 AM
TEA_BREAK_END = time(11, 0)     # 11:00 AM
LUNCH_BREAK_START = time(12, 0)  # 12:00 PM
LUNCH_BREAK_END = time(14, 0)    # 2:00 PM

def is_valid_break_time(break_type: str, current_time: datetime) -> dict:
    """Check if current time is valid for the requested break type"""
    eat_time = current_time.astimezone(EAT)
    current_time_only = eat_time.time()
    
    if break_type == "tea":
        if TEA_BREAK_START <= current_time_only <= TEA_BREAK_END:
            return {"valid": True, "message": "Tea break time"}
        else:
            return {"valid": False, "message": f"Tea break only allowed between {TEA_BREAK_START.strftime('%H:%M')} - {TEA_BREAK_END.strftime('%H:%M')} EAT"}
    
    elif break_type == "lunch":
        if LUNCH_BREAK_START <= current_time_only <= LUNCH_BREAK_END:
            return {"valid": True, "message": "Lunch break time"}
        else:
            return {"valid": False, "message": f"Lunch break only allowed between {LUNCH_BREAK_START.strftime('%H:%M')} - {LUNCH_BREAK_END.strftime('%H:%M')} EAT"}
    
    return {"valid": False, "message": "Invalid break type"}

def should_auto_start_break(current_time: datetime, last_break_start: datetime = None) -> dict:
    """Check if system should automatically start a break"""
    eat_time = current_time.astimezone(EAT)
    current_time_only = eat_time.time()
    today = eat_time.date()
    
    # Check if already had a break today
    if last_break_start:
        last_break_date = last_break_start.astimezone(EAT).date()
        if last_break_date == today:
            return {"should_start": False, "reason": "Break already taken today"}
    
    # Auto-start tea break at 10:30 AM
    if current_time_only >= TEA_BREAK_START and current_time_only <= time(10, 35):
        return {
            "should_start": True, 
            "break_type": "tea",
            "message": "Automatic tea break started"
        }
    
    # Auto-start lunch break at 12:00 PM
    if current_time_only >= LUNCH_BREAK_START and current_time_only <= time(12, 5):
        return {
            "should_start": True,
            "break_type": "lunch", 
            "message": "Automatic lunch break started"
        }
    
    return {"should_start": False, "reason": "Not break time"}

def format_time_remaining(minutes: int) -> str:
    """Format minutes into hours and minutes display"""
    if minutes <= 0:
        return "0 minutes"
    elif minutes < 60:
        return f"{minutes} minutes"
    else:
        hours = minutes // 60
        remaining_minutes = minutes % 60
        if remaining_minutes == 0:
            return f"{hours} hour{'s' if hours != 1 else ''}"
        else:
            return f"{hours} hr{'s' if hours != 1 else ''} {remaining_minutes} min"

def get_current_break_status(current_time: datetime) -> dict:
    """Get current break status without time displays"""
    eat_time = current_time.astimezone(EAT)
    current_time_only = eat_time.time()
    
    # Check if in tea break period
    if TEA_BREAK_START <= current_time_only <= TEA_BREAK_END:
        return {
            "is_break_time": True,
            "break_type": "Tea Break",
            "message": "🍵 Tea Break"
        }
    
    # Check if in lunch break period  
    elif LUNCH_BREAK_START <= current_time_only <= LUNCH_BREAK_END:
        return {
            "is_break_time": True,
            "break_type": "Lunch Break", 
            "message": "🍽️ Lunch Break"
        }
    
    # Not break time - show schedule
    else:
        return {
            "is_break_time": False,
            "message": "☕ Tea: 10:30-11:00 AM • 🍽️ Lunch: 12:00-2:00 PM"
        }
    """Check if system should automatically end a break"""
    break_start_eat = break_start_time.astimezone(EAT)
    current_eat = current_time.astimezone(EAT)
    
    start_time = break_start_eat.time()
    current_time_only = current_eat.time()
    
    # Auto-end tea break at 11:00 AM
    if TEA_BREAK_START <= start_time <= TEA_BREAK_END:
        if current_time_only >= TEA_BREAK_END:
            return {
                "should_end": True,
                "break_type": "tea",
                "message": "Tea break time ended"
            }
    
    # Auto-end lunch break at 2:00 PM
    if LUNCH_BREAK_START <= start_time <= LUNCH_BREAK_END:
        if current_time_only >= LUNCH_BREAK_END:
            return {
                "should_end": True,
                "break_type": "lunch", 
                "message": "Lunch break time ended"
            }
    
    return {"should_end": False}

def get_eat_now():
    """Get current time in EAT timezone"""
    return datetime.now(EAT)

def is_within_geofence(lat: float, lng: float, db: Session) -> bool:
    """Check if coordinates are within any active geofence"""
    geofences = db.query(Geofence).filter(Geofence.is_active == True).all()
    
    for geofence in geofences:
        distance = calculate_distance(lat, lng, geofence.latitude, geofence.longitude)
        if distance <= geofence.radius:
            return True
    return False

def calculate_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Calculate distance between two coordinates in meters"""
    R = 6371000  # Earth's radius in meters
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lng = math.radians(lng2 - lng1)
    
    a = (math.sin(delta_lat / 2) ** 2 + 
         math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lng / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return R * c

def is_late_arrival(clock_in_time: datetime) -> dict:
    """Check if arrival is late and return status with details"""
    eat_time = clock_in_time.astimezone(EAT)
    work_start = EAT.localize(datetime.combine(eat_time.date(), WORK_START_TIME))
    grace_end = work_start + timedelta(minutes=GRACE_PERIOD_MINUTES)
    
    if eat_time <= work_start:
        return {"is_late": False, "status": "on_time", "minutes_late": 0}
    elif eat_time <= grace_end:
        minutes_late = (eat_time - work_start).total_seconds() / 60
        return {"is_late": False, "status": "grace_period", "minutes_late": int(minutes_late)}
    else:
        minutes_late = (eat_time - work_start).total_seconds() / 60
        return {"is_late": True, "status": "late", "minutes_late": int(minutes_late)}

def is_early_departure(clock_out_time: datetime) -> dict:
    """Check if departure is early and return status with details"""
    eat_time = clock_out_time.astimezone(EAT)
    work_end = EAT.localize(datetime.combine(eat_time.date(), WORK_END_TIME))
    
    if eat_time >= work_end:
        overtime_minutes = (eat_time - work_end).total_seconds() / 60
        return {"is_early": False, "status": "overtime" if overtime_minutes > 30 else "on_time", "minutes_difference": int(overtime_minutes)}
    else:
        minutes_early = (work_end - eat_time).total_seconds() / 60
        return {"is_early": True, "status": "early", "minutes_difference": int(minutes_early)}

def is_weekend_or_holiday(check_date: datetime, db: Session) -> bool:
    """Check if date is weekend or holiday"""
    from models import Holiday
    
    # Check if weekend (Saturday=5, Sunday=6)
    if check_date.weekday() >= 5:
        return True
    
    # Check if holiday
    holiday = db.query(Holiday).filter(
        Holiday.date == check_date.date(),
        Holiday.is_active == True
    ).first()
    
    return holiday is not None

def calculate_work_hours(clock_in: datetime, clock_out: datetime, break_start: datetime = None, break_end: datetime = None) -> dict:
    """Calculate total work hours excluding breaks"""
    # Ensure all datetimes are timezone-aware
    if clock_in.tzinfo is None:
        clock_in = pytz.UTC.localize(clock_in)
    if clock_out.tzinfo is None:
        clock_out = pytz.UTC.localize(clock_out)
    
    total_time = clock_out - clock_in
    break_time = timedelta(0)
    
    if break_start and break_end:
        if break_start.tzinfo is None:
            break_start = pytz.UTC.localize(break_start)
        if break_end.tzinfo is None:
            break_end = pytz.UTC.localize(break_end)
        break_time = break_end - break_start
    
    work_time = total_time - break_time
    hours = work_time.total_seconds() / 3600
    
    return {
        "total_hours": round(hours, 2),
        "break_minutes": int(break_time.total_seconds() / 60),
        "is_full_day": hours >= 8.0
    }

def create_notification(db: Session, user_id: int, message: str, notification_type: str):
    """Create a notification with EAT timestamp"""
    notification = Notification(
        user_id=user_id,
        message=message,
        type=notification_type,
        created_at=get_eat_now()
    )
    db.add(notification)

def format_eat_time(dt: datetime) -> str:
    """Format datetime to EAT timezone string"""
    if dt.tzinfo is None:
        dt = pytz.UTC.localize(dt)
    eat_time = dt.astimezone(EAT)
    return eat_time.strftime("%Y-%m-%d %H:%M:%S EAT")

def should_auto_clock_in(current_time: datetime, user_location: tuple, db: Session) -> dict:
    """Check if user should automatically clock in"""
    eat_time = current_time.astimezone(EAT)
    current_time_only = eat_time.time()
    
    # Check if within work hours (7:30 AM - 9:00 AM for auto clock-in window)
    if not (time(7, 30) <= current_time_only <= time(9, 0)):
        return {"should_clock_in": False, "reason": "Outside auto clock-in window (7:30-9:00 AM)"}
    
    # Check if weekend or holiday
    if is_weekend_or_holiday(eat_time, db):
        return {"should_clock_in": False, "reason": "Weekend or holiday"}
    
    # Check if within geofence
    lat, lng = user_location
    if not is_within_geofence(lat, lng, db):
        return {"should_clock_in": False, "reason": "Outside office area"}
    
    return {
        "should_clock_in": True,
        "message": "Auto clock-in: Arrived at office"
    }

def should_auto_clock_out(current_time: datetime, user_location: tuple, clock_in_time: datetime, db: Session) -> dict:
    """Check if user should automatically clock out"""
    eat_time = current_time.astimezone(EAT)
    current_time_only = eat_time.time()
    
    # Auto clock-out after 6:00 PM or if outside geofence after 5:00 PM
    lat, lng = user_location
    is_in_geofence = is_within_geofence(lat, lng, db)
    
    # Force clock-out at 6:00 PM regardless of location
    if current_time_only >= time(18, 0):
        return {
            "should_clock_out": True,
            "message": "Auto clock-out: End of work day (6:00 PM)"
        }
    
    # Auto clock-out if left office after 5:00 PM
    if current_time_only >= time(17, 0) and not is_in_geofence:
        return {
            "should_clock_out": True,
            "message": "Auto clock-out: Left office after work hours"
        }
    
    # Check if worked minimum 8 hours and left office
    work_duration = (eat_time - clock_in_time.astimezone(EAT)).total_seconds() / 3600
    if work_duration >= 8.0 and not is_in_geofence:
        return {
            "should_clock_out": True,
            "message": "Auto clock-out: Completed 8 hours and left office"
        }
    
    return {"should_clock_out": False}
