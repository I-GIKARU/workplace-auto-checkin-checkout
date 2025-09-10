package com.awmp.attendance

import android.Manifest
import android.content.pm.PackageManager
import android.location.Location
import android.os.Bundle
import android.util.Log
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.*
import androidx.core.content.ContextCompat
import androidx.lifecycle.lifecycleScope
import com.awmp.attendance.data.AttendanceRecord
import com.awmp.attendance.data.Notification
import com.awmp.attendance.data.LeaveBalance
import com.awmp.attendance.data.LeaveRequestResponse
import com.awmp.attendance.data.Repository
import com.awmp.attendance.data.User
import com.awmp.attendance.ui.AttendanceScreen
import com.awmp.attendance.ui.LeaveScreen
import com.awmp.attendance.ui.LoginScreen
import com.awmp.attendance.ui.theme.AWMPTheme
import com.google.android.gms.location.FusedLocationProviderClient
import com.google.android.gms.location.LocationServices
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {
    private lateinit var fusedLocationClient: FusedLocationProviderClient
    private val repository = Repository()
    
    private val locationPermissionRequest = registerForActivityResult(
        ActivityResultContracts.RequestMultiplePermissions()
    ) { permissions ->
        Log.d("AWMP", "Permissions: $permissions")
    }
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        
        fusedLocationClient = LocationServices.getFusedLocationProviderClient(this)
        
        setContent {
            AWMPTheme {
                AttendanceApp()
            }
        }
        
        requestLocationPermissions()
    }
    
    @Composable
    fun AttendanceApp() {
        var isLoggedIn by remember { mutableStateOf(false) }
        var user by remember { mutableStateOf<User?>(null) }
        var token by remember { mutableStateOf("") }
        var isLoading by remember { mutableStateOf(false) }
        var attendanceRecords by remember { mutableStateOf<List<AttendanceRecord>>(emptyList()) }
        var notifications by remember { mutableStateOf<List<Notification>>(emptyList()) }
        var isClockIn by remember { mutableStateOf(true) }
        var isOnBreak by remember { mutableStateOf(false) }
        var showLeaveScreen by remember { mutableStateOf(false) }
        var leaveBalance by remember { mutableStateOf<LeaveBalance?>(null) }
        var leaveRequests by remember { mutableStateOf<List<LeaveRequestResponse>>(emptyList()) }
        
        LaunchedEffect(isLoggedIn) {
            if (isLoggedIn) {
                loadTodayAttendance(token) { records ->
                    attendanceRecords = records
                    val activeRecord = records.firstOrNull { it.clock_out == null }
                    isClockIn = activeRecord == null
                    isOnBreak = activeRecord?.break_start != null && activeRecord.break_end == null
                }
                loadNotifications(token) { notifs ->
                    notifications = notifs
                }
                loadHolidays()
                loadLeaveData(token) { balance, requests ->
                    leaveBalance = balance
                    leaveRequests = requests
                }
            }
        }
        
        if (!isLoggedIn) {
            LoginScreen(
                onLogin = { email, password ->
                    isLoading = true
                    handleLogin(email, password) { success, loginToken, loginUser ->
                        isLoading = false
                        if (success) {
                            isLoggedIn = true
                            token = loginToken
                            user = loginUser
                        }
                    }
                },
                isLoading = isLoading
            )
        } else {
            if (showLeaveScreen) {
                LeaveScreen(
                    onSubmitLeave = { leaveType, startDate, endDate, reason ->
                        handleLeaveSubmission(token, leaveType, startDate, endDate, reason) { success ->
                            if (success) {
                                loadLeaveData(token) { balance, requests ->
                                    leaveBalance = balance
                                    leaveRequests = requests
                                }
                            }
                        }
                    },
                    onBack = { showLeaveScreen = false },
                    leaveBalance = leaveBalance,
                    leaveRequests = leaveRequests,
                    isLoading = isLoading
                )
            } else {
                AttendanceScreen(
                    userName = user?.full_name ?: "",
                    isClockIn = isClockIn,
                    onClockAction = {
                        handleClockAction(token, isClockIn) { success ->
                            if (success) {
                                refreshData(token) { records, notifs ->
                                    attendanceRecords = records
                                    notifications = notifs
                                    val activeRecord = records.firstOrNull { it.clock_out == null }
                                    isClockIn = activeRecord == null
                                    isOnBreak = activeRecord?.break_start != null && activeRecord.break_end == null
                                }
                            }
                        }
                    },
                    onBreakAction = {
                        handleBreakAction(token, isOnBreak) { success ->
                            if (success) {
                                refreshData(token) { records, notifs ->
                                    attendanceRecords = records
                                    notifications = notifs
                                    val activeRecord = records.firstOrNull { it.clock_out == null }
                                    isOnBreak = activeRecord?.break_start != null && activeRecord.break_end == null
                                }
                            }
                        }
                    },
                    onRandomCheckIn = {
                        handleRandomCheckIn(token) { success ->
                            if (success) {
                                loadNotifications(token) { notifs ->
                                    notifications = notifs
                                }
                            }
                        }
                    },
                    onLeaveManagement = { showLeaveScreen = true },
                    onLogout = {
                        isLoggedIn = false
                        token = ""
                        user = null
                    },
                    attendanceRecords = attendanceRecords,
                    notifications = notifications,
                    isOnBreak = isOnBreak,
                    isLoading = isLoading
                )
            }
        }
    }
    
    private fun handleLogin(email: String, password: String, callback: (Boolean, String, User?) -> Unit) {
        lifecycleScope.launch {
            try {
                val response = repository.login(email, password)
                if (response.isSuccessful) {
                    val loginResponse = response.body()
                    callback(true, loginResponse?.access_token ?: "", loginResponse?.user)
                } else {
                    callback(false, "", null)
                }
            } catch (e: Exception) {
                callback(false, "", null)
            }
        }
    }
    
    private fun handleClockAction(token: String, isClockIn: Boolean, callback: (Boolean) -> Unit) {
        getCurrentLocation { lat, lng ->
            lifecycleScope.launch {
                try {
                    val response = if (isClockIn) {
                        repository.clockIn(token, lat, lng)
                    } else {
                        repository.clockOut(token, lat, lng)
                    }
                    callback(response.isSuccessful)
                } catch (e: Exception) {
                    callback(false)
                }
            }
        }
    }
    
    private fun handleBreakAction(token: String, isOnBreak: Boolean, callback: (Boolean) -> Unit) {
        getCurrentLocation { lat, lng ->
            lifecycleScope.launch {
                try {
                    val response = if (isOnBreak) {
                        repository.endBreak(token, lat, lng)
                    } else {
                        repository.startBreak(token, lat, lng)
                    }
                    callback(response.isSuccessful)
                } catch (e: Exception) {
                    callback(false)
                }
            }
        }
    }
    
    private fun handleRandomCheckIn(token: String, callback: (Boolean) -> Unit) {
        getCurrentLocation { lat, lng ->
            lifecycleScope.launch {
                try {
                    val response = repository.randomCheckIn(token, lat, lng)
                    callback(response.isSuccessful)
                } catch (e: Exception) {
                    callback(false)
                }
            }
        }
    }
    
    private fun loadTodayAttendance(token: String, callback: (List<AttendanceRecord>) -> Unit) {
        lifecycleScope.launch {
            try {
                val response = repository.getTodayAttendance(token)
                if (response.isSuccessful) {
                    callback(response.body() ?: emptyList())
                }
            } catch (e: Exception) {
                callback(emptyList())
            }
        }
    }
    
    private fun loadNotifications(token: String, callback: (List<Notification>) -> Unit) {
        lifecycleScope.launch {
            try {
                val response = repository.getNotifications(token)
                if (response.isSuccessful) {
                    callback(response.body() ?: emptyList())
                }
            } catch (e: Exception) {
                callback(emptyList())
            }
        }
    }
    
    private fun loadHolidays() {
        lifecycleScope.launch {
            try {
                repository.getHolidays()
            } catch (e: Exception) {
                Log.e("AWMP", "Load holidays error: ${e.message}", e)
            }
        }
    }
    
    private fun loadLeaveData(token: String, callback: (LeaveBalance?, List<LeaveRequestResponse>) -> Unit) {
        lifecycleScope.launch {
            try {
                val balanceResponse = repository.getLeaveBalance(token)
                val requestsResponse = repository.getLeaveRequests(token)
                
                val balance = if (balanceResponse.isSuccessful) balanceResponse.body() else null
                val requests = if (requestsResponse.isSuccessful) requestsResponse.body() ?: emptyList() else emptyList()
                
                callback(balance, requests)
            } catch (e: Exception) {
                callback(null, emptyList())
            }
        }
    }
    
    private fun handleLeaveSubmission(token: String, leaveType: String, startDate: String, endDate: String, reason: String, callback: (Boolean) -> Unit) {
        lifecycleScope.launch {
            try {
                val response = repository.submitLeaveRequest(token, leaveType, startDate, endDate, reason)
                callback(response.isSuccessful)
            } catch (e: Exception) {
                callback(false)
            }
        }
    }
    
    private fun refreshData(token: String, callback: (List<AttendanceRecord>, List<Notification>) -> Unit) {
        lifecycleScope.launch {
            try {
                val attendanceResponse = repository.getTodayAttendance(token)
                val notificationsResponse = repository.getNotifications(token)
                
                val records = if (attendanceResponse.isSuccessful) {
                    attendanceResponse.body() ?: emptyList()
                } else emptyList()
                
                val notifications = if (notificationsResponse.isSuccessful) {
                    notificationsResponse.body() ?: emptyList()
                } else emptyList()
                
                callback(records, notifications)
            } catch (e: Exception) {
                callback(emptyList(), emptyList())
            }
        }
    }
    
    private fun getCurrentLocation(callback: (Double, Double) -> Unit) {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) 
            == PackageManager.PERMISSION_GRANTED) {
            fusedLocationClient.lastLocation.addOnSuccessListener { location: Location? ->
                location?.let {
                    callback(it.latitude, it.longitude)
                } ?: callback(0.0, 0.0)
            }
        } else {
            callback(0.0, 0.0)
        }
    }
    
    private fun requestLocationPermissions() {
        locationPermissionRequest.launch(arrayOf(
            Manifest.permission.ACCESS_FINE_LOCATION,
            Manifest.permission.ACCESS_COARSE_LOCATION
        ))
    }
}
