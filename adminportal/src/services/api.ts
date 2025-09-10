import { LoginCredentials, AuthResponse, DashboardData, User } from '@/models/types';

const API_BASE = 'http://localhost:8000/api';

export class ApiService {
  static async login(credentials: LoginCredentials): Promise<AuthResponse> {
    const response = await fetch(`${API_BASE}/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(credentials)
    });
    
    if (!response.ok) throw new Error('Login failed');
    return response.json();
  }

  static async getDashboard(token: string): Promise<DashboardData> {
    const response = await fetch(`${API_BASE}/admin/dashboard`, {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    
    if (!response.ok) throw new Error('Failed to fetch dashboard');
    return response.json();
  }

  static async getEmployees(token: string): Promise<User[]> {
    const response = await fetch(`${API_BASE}/admin/employees`, {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    
    if (!response.ok) throw new Error('Failed to fetch employees');
    return response.json();
  }
}
