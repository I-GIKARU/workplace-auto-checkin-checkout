# AWMP Backend - Phase 1 MVP

Automated Geofence Attendance & Workforce Management Platform Backend

## Features Implemented (Phase 1)

✅ **Core Geofence Functionality**
- Automatic clock-in/clock-out with GPS validation
- Geofence boundary checking
- Location-based attendance tracking

✅ **User Management**
- User registration and authentication
- JWT token-based security
- Role-based access (employee/admin)

✅ **Real-time Notifications**
- Late arrival alerts
- Early departure notifications
- Admin notification system

✅ **Employee Dashboard**
- Personal attendance history
- Today's attendance status
- Notification center

✅ **Admin Dashboard**
- Real-time employee status
- Attendance overview
- Employee management
- Geofence configuration

## Setup

1. **Install uv** (if not already installed):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. **Run setup script**:
```bash
chmod +x setup.sh
./setup.sh
```

3. **Configure database**:
   - Update `.env` file with your PostgreSQL credentials
   - Ensure PostgreSQL is running

4. **Start the server**:
```bash
source .venv/bin/activate
python run.py
```

## API Endpoints

### Authentication
- `POST /api/register` - Register new user
- `POST /api/login` - User login

### Employee
- `POST /api/clock-in` - Clock in with GPS
- `POST /api/clock-out` - Clock out
- `GET /api/attendance/today` - Today's attendance
- `GET /api/attendance/history` - Attendance history
- `GET /api/notifications` - User notifications

### Admin
- `GET /api/admin/dashboard` - Admin dashboard
- `GET /api/admin/employees` - Employee list
- `POST /api/admin/geofence` - Create geofence

## Default Credentials

- **Admin**: admin@awmp.com / admin123

## Database Schema

- **Users**: Employee and admin accounts
- **AttendanceRecord**: Clock-in/out records with GPS
- **Geofence**: Office location boundaries
- **Notification**: System alerts and notifications
