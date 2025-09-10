package com.awmp.attendance.data

import retrofit2.Response
import retrofit2.http.*

data class LoginRequest(val email: String, val password: String)
data class LoginResponse(val access_token: String, val user: User)
data class User(val id: Int, val email: String, val full_name: String, val role: String)
data class ClockRequest(val latitude: Double, val longitude: Double)
data class ClockResponse(
    val message: String, 
    val is_valid: Boolean? = null,
    val action: String? = null,
    val time_eat: String? = null,
    val status: String? = null,
    val total_hours: Double? = null,
    val break_type: String? = null
)
data class AttendanceRecord(
    val id: Int,
    val clock_in: String,
    val clock_out: String?,
    val break_start: String?,
    val break_end: String?,
    val is_valid: Boolean
)
data class Holiday(
    val id: Int,
    val name: String,
    val date: String,
    val is_active: Boolean
)
data class Notification(
    val id: Int,
    val message: String,
    val type: String,
    val is_read: Boolean,
    val created_at: String
)
data class LeaveRequest(
    val leave_type: String,
    val start_date: String,
    val end_date: String,
    val reason: String
)
data class LeaveRequestResponse(
    val id: Int,
    val user_id: Int,
    val leave_type: String,
    val start_date: String,
    val end_date: String,
    val reason: String,
    val status: String,
    val created_at: String
)
data class LeaveBalance(
    val id: Int,
    val user_id: Int,
    val vacation_days: Int,
    val sick_days: Int,
    val personal_days: Int,
    val year: Int
)

data class BreakStatus(
    val current_time_eat: String,
    val user_on_break: Boolean,
    val is_break_time: Boolean,
    val break_type: String?,
    val time_remaining_minutes: Int?,
    val next_break: String?,
    val time_until_minutes: Int?,
    val message: String
)

interface ApiService {
    @POST("api/login")
    suspend fun login(@Body request: LoginRequest): Response<LoginResponse>
    
    @POST("api/clock-in")
    suspend fun clockIn(
        @Header("Authorization") token: String,
        @Body request: ClockRequest
    ): Response<ClockResponse>
    
    @POST("api/clock-out")
    suspend fun clockOut(
        @Header("Authorization") token: String,
        @Body request: ClockRequest
    ): Response<ClockResponse>
    
    @POST("api/check-auto-breaks")
    suspend fun checkAutoBreaks(
        @Header("Authorization") token: String
    ): Response<ClockResponse>
    
    @POST("api/random-checkin")
    suspend fun randomCheckIn(
        @Header("Authorization") token: String,
        @Body request: ClockRequest
    ): Response<ClockResponse>
    
    @GET("api/attendance/today")
    suspend fun getTodayAttendance(
        @Header("Authorization") token: String
    ): Response<List<AttendanceRecord>>
    
    @GET("api/holidays")
    suspend fun getHolidays(): Response<List<Holiday>>
    
    @GET("api/notifications")
    suspend fun getNotifications(
        @Header("Authorization") token: String
    ): Response<List<Notification>>
    
    @POST("api/leave-request")
    suspend fun submitLeaveRequest(
        @Header("Authorization") token: String,
        @Body request: LeaveRequest
    ): Response<ClockResponse>
    
    @POST("api/check-auto-attendance")
    suspend fun checkAutoAttendance(
        @Header("Authorization") token: String,
        @Body request: ClockRequest
    ): Response<ClockResponse>
    
    @GET("api/break-status")
    suspend fun getBreakStatus(
        @Header("Authorization") token: String
    ): Response<BreakStatus>
    
    @GET("api/leave-requests")
    suspend fun getLeaveRequests(
        @Header("Authorization") token: String
    ): Response<List<LeaveRequestResponse>>
    
    @GET("api/leave-balance")
    suspend fun getLeaveBalance(
        @Header("Authorization") token: String
    ): Response<LeaveBalance>
}
