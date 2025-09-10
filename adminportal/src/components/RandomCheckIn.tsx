'use client';

import { useState, useEffect } from 'react';
import { RandomCheckIn } from '@/models/types';

interface RandomCheckInProps {
  token: string;
}

export default function RandomCheckInManagement({ token }: RandomCheckInProps) {
  const [checkIns, setCheckIns] = useState<RandomCheckIn[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchCheckIns();
  }, []);

  const fetchCheckIns = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/admin/random-checkins', {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });
      const data = await response.json();
      setCheckIns(data);
    } catch (error) {
      console.error('Error fetching random check-ins:', error);
    }
  };

  const triggerRandomCheckIn = async () => {
    setLoading(true);
    
    try {
      const response = await fetch('http://localhost:8000/api/admin/trigger-random-checkin', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const result = await response.json();
        alert(result.message);
        fetchCheckIns();
      }
    } catch (error) {
      console.error('Error triggering random check-in:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white shadow rounded-lg p-6">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-lg font-medium text-gray-900">Random Check-ins</h2>
        <button
          onClick={triggerRandomCheckIn}
          disabled={loading}
          className="bg-orange-600 text-white px-4 py-2 rounded-md hover:bg-orange-700 disabled:opacity-50"
        >
          {loading ? 'Triggering...' : 'Trigger Random Check-in'}
        </button>
      </div>

      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Employee ID
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Timestamp
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Location
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Valid
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {checkIns.map((checkIn) => (
              <tr key={checkIn.id}>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  {checkIn.user_id}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  {new Date(checkIn.timestamp).toLocaleString()}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  {checkIn.latitude.toFixed(6)}, {checkIn.longitude.toFixed(6)}
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                    checkIn.is_valid 
                      ? 'bg-green-100 text-green-800' 
                      : 'bg-red-100 text-red-800'
                  }`}>
                    {checkIn.is_valid ? 'Valid' : 'Invalid'}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
