# AWMP - Automated Workforce Management Platform

Complete geofence-based attendance system with backend API, admin portal, and mobile app.

## Project Structure

```
awmp/
├── backend/          # Python FastAPI backend
├── adminportal/      # Next.js admin dashboard  
└── app/             # Android mobile app
```

## Quick Start

### Backend (FastAPI)
```bash
cd backend
./setup.sh
source .venv/bin/activate
python run.py
```

### Admin Portal (Next.js)
```bash
cd adminportal
npm run dev
```

### Mobile App (Android)
```bash
./gradlew assembleDebug
```

## Features

✅ **Phase 1 MVP Complete**
- Geofence-based clock-in/out
- Real-time admin dashboard
- Employee mobile app
- JWT authentication
- Location validation
- Attendance tracking

✅ **Phase 2 Complete**
- Holiday management system
- Lunch/tea break tracking
- Random check-in functionality
- Enhanced admin dashboard with break status
- Mobile app break controls
- Notification system for random check-ins

✅ **Phase 3 Complete**
- Leave request submission system
- Admin leave approval workflow
- Leave balance tracking
- Employee leave history
- Automated leave notifications

## Default Credentials

**Admin Portal:** admin@awmp.com / admin123  
**Mobile App:** employee@test.com / test123

## Tech Stack

- **Backend:** Python, FastAPI, PostgreSQL
- **Admin:** Next.js, TypeScript, Tailwind CSS
- **Mobile:** Kotlin, Jetpack Compose, Retrofit

## Phase 3 Features

### Leave Management System
- Employees can submit leave requests via mobile app
- Three leave types: vacation, sick, personal
- Admin approval workflow with notifications
- Leave balance tracking (20 vacation, 10 sick, 5 personal days)
- Real-time status updates and history

### Leave Request Workflow
1. Employee submits request with dates and reason
2. Admin receives notification for approval
3. Admin approves/rejects via web portal
4. Employee receives notification of decision
5. System tracks remaining leave balance
# workplace-auto-checkin-checkout
