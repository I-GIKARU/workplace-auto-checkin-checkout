'use client';

import { useState, useEffect } from 'react';
import { Holiday } from '@/models/types';

interface HolidayManagementProps {
  token: string;
}

export default function HolidayManagement({ token }: HolidayManagementProps) {
  const [holidays, setHolidays] = useState<Holiday[]>([]);
  const [newHoliday, setNewHoliday] = useState({ name: '', date: '' });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchHolidays();
  }, []);

  const fetchHolidays = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/holidays');
      const data = await response.json();
      setHolidays(data);
    } catch (error) {
      console.error('Error fetching holidays:', error);
    }
  };

  const createHoliday = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const response = await fetch('http://localhost:8000/api/admin/holiday', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify(newHoliday),
      });

      if (response.ok) {
        setNewHoliday({ name: '', date: '' });
        fetchHolidays();
      }
    } catch (error) {
      console.error('Error creating holiday:', error);
    } finally {
      setLoading(false);
    }
  };

  const deleteHoliday = async (id: number) => {
    try {
      const response = await fetch(`http://localhost:8000/api/admin/holiday/${id}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (response.ok) {
        fetchHolidays();
      }
    } catch (error) {
      console.error('Error deleting holiday:', error);
    }
  };

  return (
    <div className="bg-white shadow rounded-lg p-6">
      <h2 className="text-lg font-medium text-gray-900 mb-4">Holiday Management</h2>
      
      <form onSubmit={createHoliday} className="mb-6">
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <input
            type="text"
            placeholder="Holiday name"
            value={newHoliday.name}
            onChange={(e) => setNewHoliday({ ...newHoliday, name: e.target.value })}
            className="border border-gray-300 rounded-md px-3 py-2"
            required
          />
          <input
            type="date"
            value={newHoliday.date}
            onChange={(e) => setNewHoliday({ ...newHoliday, date: e.target.value })}
            className="border border-gray-300 rounded-md px-3 py-2"
            required
          />
          <button
            type="submit"
            disabled={loading}
            className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? 'Adding...' : 'Add Holiday'}
          </button>
        </div>
      </form>

      <div className="space-y-2">
        {holidays.map((holiday) => (
          <div key={holiday.id} className="flex justify-between items-center p-3 bg-gray-50 rounded-md">
            <div>
              <span className="font-medium">{holiday.name}</span>
              <span className="text-gray-500 ml-2">{holiday.date}</span>
            </div>
            <button
              onClick={() => deleteHoliday(holiday.id)}
              className="text-red-600 hover:text-red-800"
            >
              Delete
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
