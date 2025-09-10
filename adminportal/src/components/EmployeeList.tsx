import { User } from '@/models/types';

interface EmployeeListProps {
  employees: User[];
}

export default function EmployeeList({ employees }: EmployeeListProps) {
  return (
    <div className="bg-white shadow overflow-hidden sm:rounded-md">
      <div className="px-4 py-5 sm:px-6">
        <h3 className="text-lg leading-6 font-medium text-gray-900">All Employees</h3>
        <p className="mt-1 max-w-2xl text-sm text-gray-500">Manage your workforce</p>
      </div>
      <ul className="divide-y divide-gray-200">
        {employees.map((employee) => (
          <li key={employee.id} className="px-4 py-4 sm:px-6">
            <div className="flex items-center justify-between">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <div className={`w-3 h-3 rounded-full ${employee.is_active ? 'bg-green-400' : 'bg-gray-400'}`}></div>
                </div>
                <div className="ml-4">
                  <div className="text-sm font-medium text-gray-900">{employee.full_name}</div>
                  <div className="text-sm text-gray-500">{employee.email}</div>
                </div>
              </div>
              <div className="flex items-center space-x-4">
                <div className={`px-2 py-1 text-xs rounded-full ${
                  employee.role === 'admin' ? 'bg-blue-100 text-blue-800' : 'bg-gray-100 text-gray-800'
                }`}>
                  {employee.role}
                </div>
                <div className={`px-2 py-1 text-xs rounded-full ${
                  employee.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                }`}>
                  {employee.is_active ? 'Active' : 'Inactive'}
                </div>
              </div>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
