'use client';

import { useAuth } from '@/hooks/useAuth';
import { useDashboard } from '@/hooks/useDashboard';
import LoginForm from '@/components/LoginForm';
import Header from '@/components/Header';
import StatsCards from '@/components/StatsCards';
import AttendanceList from '@/components/AttendanceList';
import EmployeeList from '@/components/EmployeeList';
import HolidayManagement from '@/components/HolidayManagement';
import RandomCheckInManagement from '@/components/RandomCheckIn';
import LeaveManagement from '@/components/LeaveManagement';

export default function AdminDashboard() {
  const { isLoggedIn, token, login, logout, loading: authLoading } = useAuth();
  const { dashboard, employees, loading: dataLoading } = useDashboard(token);

  if (!isLoggedIn) {
    return <LoginForm onLogin={login} loading={authLoading} />;
  }

  return (
    <div className="min-h-screen bg-gray-100">
      <Header onLogout={logout} />
      
      <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        {dataLoading ? (
          <div className="flex justify-center items-center h-64">
            <div className="text-lg">Loading...</div>
          </div>
        ) : (
          <div className="space-y-8">
            {dashboard && <StatsCards dashboard={dashboard} />}
            
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <HolidayManagement token={token} />
              <RandomCheckInManagement token={token} />
            </div>
            
            <LeaveManagement token={token} />
            
            {dashboard && <AttendanceList records={dashboard.records} employees={employees} />}
            <EmployeeList employees={employees} />
          </div>
        )}
      </main>
    </div>
  );
}
