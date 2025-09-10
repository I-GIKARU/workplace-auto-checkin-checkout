export interface User {
  id: number;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
}

export interface AttendanceRecord {
  id: number;
  user_id: number;
  clock_in: string;
  clock_out: string | null;
  break_start: string | null;
  break_end: string | null;
  is_valid: boolean;
  latitude: number;
  longitude: number;
}

export interface DashboardData {
  total_employees: number;
  clocked_in: number;
  completed_shifts: number;
  on_break: number;
  records: AttendanceRecord[];
}

export interface Holiday {
  id: number;
  name: string;
  date: string;
  is_active: boolean;
  created_at: string;
}

export interface RandomCheckIn {
  id: number;
  user_id: number;
  latitude: number;
  longitude: number;
  timestamp: string;
  is_valid: boolean;
}

export interface LeaveRequest {
  id: number;
  user_id: number;
  leave_type: string;
  start_date: string;
  end_date: string;
  reason: string;
  status: string;
  created_at: string;
  approved_by: number | null;
  approved_at: string | null;
}

export interface LeaveBalance {
  id: number;
  user_id: number;
  vacation_days: number;
  sick_days: number;
  personal_days: number;
  year: number;
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}
