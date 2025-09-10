package com.awmp.attendance.data

import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory

class Repository {
    private val api = Retrofit.Builder()
        .baseUrl("https://e2807e27c037.ngrok-free.app/")
        .addConverterFactory(GsonConverterFactory.create())
        .build()
        .create(ApiService::class.java)
    
    suspend fun login(email: String, password: String) = 
        api.login(LoginRequest(email, password))
    
    suspend fun clockIn(token: String, lat: Double, lng: Double) = 
        api.clockIn("Bearer $token", ClockRequest(lat, lng))
    
    suspend fun clockOut(token: String, lat: Double, lng: Double) = 
        api.clockOut("Bearer $token", ClockRequest(lat, lng))
    
    suspend fun checkAutoBreaks(token: String) = 
        api.checkAutoBreaks("Bearer $token")
    
    suspend fun randomCheckIn(token: String, lat: Double, lng: Double) = 
        api.randomCheckIn("Bearer $token", ClockRequest(lat, lng))
    
    suspend fun getTodayAttendance(token: String) = 
        api.getTodayAttendance("Bearer $token")
    
    suspend fun getHolidays() = 
        api.getHolidays()
    
    suspend fun getNotifications(token: String) = 
        api.getNotifications("Bearer $token")
    
    suspend fun submitLeaveRequest(token: String, leaveType: String, startDate: String, endDate: String, reason: String) = 
        api.submitLeaveRequest("Bearer $token", LeaveRequest(leaveType, startDate, endDate, reason))
    
    suspend fun checkAutoAttendance(token: String, lat: Double, lng: Double) = 
        api.checkAutoAttendance("Bearer $token", ClockRequest(lat, lng))
    
    suspend fun getBreakStatus(token: String) = 
        api.getBreakStatus("Bearer $token")
    
    suspend fun getLeaveRequests(token: String) = 
        api.getLeaveRequests("Bearer $token")
    
    suspend fun getLeaveBalance(token: String) = 
        api.getLeaveBalance("Bearer $token")
}
