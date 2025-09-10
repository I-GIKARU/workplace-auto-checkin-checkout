import { DashboardData } from '@/models/types';

interface StatsCardsProps {
  dashboard: DashboardData;
}

export default function StatsCards({ dashboard }: StatsCardsProps) {
  const stats = [
    {
      title: 'Total Employees',
      value: dashboard.total_employees,
      icon: '👥',
      color: 'bg-blue-500'
    },
    {
      title: 'Currently Clocked In',
      value: dashboard.clocked_in,
      icon: '✓',
      color: 'bg-green-500'
    },
    {
      title: 'On Break',
      value: dashboard.on_break,
      icon: '☕',
      color: 'bg-orange-500'
    },
    {
      title: 'Completed Shifts Today',
      value: dashboard.completed_shifts,
      icon: '📊',
      color: 'bg-purple-500'
    }
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
      {stats.map((stat, index) => (
        <div key={index} className="bg-white overflow-hidden shadow rounded-lg">
          <div className="p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className={`w-8 h-8 ${stat.color} rounded-full flex items-center justify-center`}>
                  <span className="text-white font-bold">{stat.icon}</span>
                </div>
              </div>
              <div className="ml-5 w-0 flex-1">
                <dl>
                  <dt className="text-sm font-medium text-gray-500 truncate">{stat.title}</dt>
                  <dd className="text-lg font-medium text-gray-900">{stat.value}</dd>
                </dl>
              </div>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
