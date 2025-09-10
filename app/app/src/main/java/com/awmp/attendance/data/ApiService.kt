package com.awmp.attendance.data

import retrofit2.Response
import retrofit2.http.*

data class LoginRequest(val email: String, val password: String)
data class LoginResponse(val access_token: String, val user: User)
data class User(val id: Int, val email: String, val full_name: String, val role: String)
data class ClockRequest(val latitude: Double, val longitude: Double)
data class ClockResponse(val message: String, val is_valid: Boolean? = null)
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
    
    @POST("api/break-start")
    suspend fun startBreak(
        @Header("Authorization") token: String,
        @Body request: ClockRequest
    ): Response<ClockResponse>
    
    @POST("api/break-end")
    suspend fun endBreak(
        @Header("Authorization") token: String,
        @Body request: ClockRequest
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
    
    @GET("api/leave-requests")
    suspend fun getLeaveRequests(
        @Header("Authorization") token: String
    ): Response<List<LeaveRequestResponse>>
    
    @GET("api/leave-balance")
    suspend fun getLeaveBalance(
        @Header("Authorization") token: String
    ): Response<LeaveBalance>
}
