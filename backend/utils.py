import math
from datetime import datetime, time
from sqlalchemy.orm import Session
from models import Geofence, Notification

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two points using Haversine formula"""
    R = 6371000  # Earth's radius in meters
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c

def is_within_geofence(lat, lon, db: Session):
    """Check if coordinates are within any active geofence"""
    geofences = db.query(Geofence).filter(Geofence.is_active == True).all()
    
    for geofence in geofences:
        distance = calculate_distance(lat, lon, geofence.latitude, geofence.longitude)
        if distance <= geofence.radius:
            return True
    return False

def create_notification(db: Session, user_id: int, message: str, notification_type: str):
    """Create a new notification"""
    notification = Notification(
        user_id=user_id,
        message=message,
        type=notification_type,
        created_at=datetime.utcnow()
    )
    db.add(notification)
    db.commit()
    return notification

def is_late_arrival(clock_in_time: datetime, work_start_time: time = time(9, 0)):
    """Check if employee is late"""
    return clock_in_time.time() > work_start_time

def is_early_departure(clock_out_time: datetime, work_end_time: time = time(17, 0)):
    """Check if employee left early"""
    return clock_out_time.time() < work_end_time
