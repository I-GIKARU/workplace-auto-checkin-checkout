import { useState, useEffect } from 'react';
import { ApiService } from '@/services/api';
import { DashboardData, User } from '@/models/types';

export const useDashboard = (token: string) => {
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [employees, setEmployees] = useState<User[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchData = async () => {
    if (!token) return;
    
    setLoading(true);
    try {
      const [dashboardData, employeeData] = await Promise.all([
        ApiService.getDashboard(token),
        ApiService.getEmployees(token)
      ]);
      
      setDashboard(dashboardData);
      setEmployees(employeeData);
    } catch (error) {
      console.error('Failed to fetch data:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [token]);

  return { dashboard, employees, loading, refetch: fetchData };
};
