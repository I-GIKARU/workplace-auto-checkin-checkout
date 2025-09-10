from pydantic import BaseModel
from datetime import datetime, date
from typing import Optional, List
from enum import Enum

class LeaveTypeEnum(str, Enum):
    VACATION = "vacation"
    SICK = "sick"
    PERSONAL = "personal"

class LeaveStatusEnum(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str
    role: str = "employee"

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    is_active: bool
    
    class Config:
        from_attributes = True

class ClockInOut(BaseModel):
    latitude: float
    longitude: float

class AttendanceResponse(BaseModel):
    id: int
    user_id: int
    clock_in: datetime
    clock_out: Optional[datetime]
    break_start: Optional[datetime]
    break_end: Optional[datetime]
    is_valid: bool
    
    class Config:
        from_attributes = True

class GeofenceCreate(BaseModel):
    name: str
    latitude: float
    longitude: float
    radius: float

class NotificationResponse(BaseModel):
    id: int
    message: str
    type: str
    is_read: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class HolidayCreate(BaseModel):
    name: str
    date: date

class HolidayResponse(BaseModel):
    id: int
    name: str
    date: date
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class RandomCheckInResponse(BaseModel):
    id: int
    user_id: int
    latitude: float
    longitude: float
    timestamp: datetime
    is_valid: bool
    
    class Config:
        from_attributes = True

class LeaveRequestCreate(BaseModel):
    leave_type: LeaveTypeEnum
    start_date: date
    end_date: date
    reason: str

class LeaveRequestResponse(BaseModel):
    id: int
    user_id: int
    leave_type: str
    start_date: date
    end_date: date
    reason: str
    status: str
    created_at: datetime
    approved_by: Optional[int]
    approved_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class LeaveBalanceResponse(BaseModel):
    id: int
    user_id: int
    vacation_days: int
    sick_days: int
    personal_days: int
    year: int
    
    class Config:
        from_attributes = True

class LeaveApproval(BaseModel):
    status: LeaveStatusEnum
