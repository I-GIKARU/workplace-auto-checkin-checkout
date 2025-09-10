import { AttendanceRecord, User } from '@/models/types';

interface AttendanceListProps {
  records: AttendanceRecord[];
  employees: User[];
}

export default function AttendanceList({ records, employees }: AttendanceListProps) {
  return (
    <div className="bg-white shadow overflow-hidden sm:rounded-md mb-8">
      <div className="px-4 py-5 sm:px-6">
        <h3 className="text-lg leading-6 font-medium text-gray-900">Today's Attendance</h3>
        <p className="mt-1 max-w-2xl text-sm text-gray-500">Real-time attendance tracking</p>
      </div>
      <ul className="divide-y divide-gray-200">
        {records.map((record) => {
          const employee = employees.find(emp => emp.id === record.user_id);
          const isOnBreak = record.break_start && !record.break_end;
          
          return (
            <li key={record.id} className="px-4 py-4 sm:px-6">
              <div className="flex items-center justify-between">
                <div className="flex items-center">
                  <div className="flex-shrink-0">
                    <div className={`w-3 h-3 rounded-full ${record.is_valid ? 'bg-green-400' : 'bg-red-400'}`}></div>
                  </div>
                  <div className="ml-4">
                    <div className="text-sm font-medium text-gray-900">
                      {employee?.full_name || `User ${record.user_id}`}
                    </div>
                    <div className="text-sm text-gray-500">
                      {employee?.email}
                    </div>
                  </div>
                </div>
                <div className="flex items-center space-x-4">
                  <div className="text-sm text-gray-900">
                    <span className="font-medium">In:</span> {new Date(record.clock_in).toLocaleTimeString()}
                  </div>
                  {record.clock_out && (
                    <div className="text-sm text-gray-900">
                      <span className="font-medium">Out:</span> {new Date(record.clock_out).toLocaleTimeString()}
                    </div>
                  )}
                  {isOnBreak && (
                    <div className="px-2 py-1 text-xs rounded-full bg-orange-100 text-orange-800">
                      On Break
                    </div>
                  )}
                  <div className={`px-2 py-1 text-xs rounded-full ${
                    record.is_valid ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                  }`}>
                    {record.is_valid ? 'Valid' : 'Invalid Location'}
                  </div>
                </div>
              </div>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
