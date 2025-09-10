package com.awmp.attendance.ui

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import com.awmp.attendance.data.AttendanceRecord
import com.awmp.attendance.data.Notification
import java.text.SimpleDateFormat
import java.util.*

@Composable
fun AttendanceScreen(
    userName: String,
    isClockIn: Boolean,
    onClockAction: () -> Unit,
    onBreakAction: () -> Unit,
    onRandomCheckIn: () -> Unit,
    onLeaveManagement: () -> Unit,
    onLogout: () -> Unit,
    attendanceRecords: List<AttendanceRecord>,
    notifications: List<Notification>,
    isOnBreak: Boolean = false,
    isLoading: Boolean = false,
    breakStatus: String = "Break Schedule: Tea 10:30-11:00 AM • Lunch 12:00-2:00 PM EAT"
) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(16.dp)
    ) {
        // Header
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = "Welcome, $userName",
                style = MaterialTheme.typography.headlineSmall
            )
            TextButton(onClick = onLogout) {
                Text("Logout")
            }
        }
        
        Spacer(modifier = Modifier.height(16.dp))
        
        // Notifications
        if (notifications.isNotEmpty()) {
            Card(
                modifier = Modifier.fillMaxWidth(),
                colors = CardDefaults.cardColors(containerColor = Color(0xFFFFF3CD))
            ) {
                Column(modifier = Modifier.padding(16.dp)) {
                    Text(
                        text = "Notifications",
                        style = MaterialTheme.typography.titleSmall,
                        color = Color(0xFF856404)
                    )
                    notifications.take(3).forEach { notification ->
                        Text(
                            text = notification.message,
                            style = MaterialTheme.typography.bodySmall,
                            color = Color(0xFF856404),
                            modifier = Modifier.padding(top = 4.dp)
                        )
                    }
                }
            }
            Spacer(modifier = Modifier.height(16.dp))
        }
        
        // Clock In/Out Button
        Card(
            modifier = Modifier.fillMaxWidth(),
            colors = CardDefaults.cardColors(
                containerColor = when {
                    isOnBreak -> Color(0xFFFF9800)
                    isClockIn -> Color(0xFF4CAF50)
                    else -> Color(0xFFFF5722)
                }
            )
        ) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(24.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                Text(
                    text = when {
                        isOnBreak -> "Currently on Break"
                        isClockIn -> "Ready to Clock In"
                        else -> "Currently Clocked In"
                    },
                    style = MaterialTheme.typography.titleMedium,
                    color = Color.White
                )
                
                Spacer(modifier = Modifier.height(16.dp))
                
                Row(
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    Button(
                        onClick = onClockAction,
                        enabled = !isLoading && !isOnBreak,
                        colors = ButtonDefaults.buttonColors(
                            containerColor = Color.White,
                            contentColor = if (isClockIn) Color(0xFF4CAF50) else Color(0xFFFF5722)
                        )
                    ) {
                        if (isLoading) {
                            CircularProgressIndicator(modifier = Modifier.size(16.dp))
                        } else {
                            Text(if (isClockIn) "Clock In" else "Clock Out")
                        }
                    }
                    
                    if (!isClockIn) {
                        Card(
                            modifier = Modifier.fillMaxWidth(),
                            colors = CardDefaults.cardColors(
                                containerColor = if (isOnBreak) Color(0xFFFF9800) else Color(0xFFE8F5E8)
                            )
                        ) {
                            Column(modifier = Modifier.padding(12.dp)) {
                                Text(
                                    text = if (isOnBreak) "🍵 Currently on Break" else "⏰ Break Status",
                                    style = MaterialTheme.typography.titleSmall,
                                    color = if (isOnBreak) Color.White else Color.Black
                                )
                                Text(
                                    text = breakStatus,
                                    style = MaterialTheme.typography.bodySmall,
                                    color = if (isOnBreak) Color.White else Color.Gray
                                )
                            }
                        }
                    }
                }
            }
        }
        
        Spacer(modifier = Modifier.height(16.dp))
        
        // Random Check-in Button
        Button(
            onClick = onRandomCheckIn,
            modifier = Modifier.fillMaxWidth(),
            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF9C27B0))
        ) {
            Text("Submit Random Check-in", color = Color.White)
        }
        
        Spacer(modifier = Modifier.height(8.dp))
        
        // Leave Management Button
        Button(
            onClick = onLeaveManagement,
            modifier = Modifier.fillMaxWidth(),
            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF2196F3))
        ) {
            Text("Leave Management", color = Color.White)
        }
        
        Spacer(modifier = Modifier.height(24.dp))
        
        // Today's Records
        Text(
            text = "Today's Attendance",
            style = MaterialTheme.typography.titleMedium
        )
        
        Spacer(modifier = Modifier.height(8.dp))
        
        LazyColumn {
            items(attendanceRecords) { record ->
                AttendanceRecordItem(record)
            }
        }
    }
}

@Composable
fun AttendanceRecordItem(record: AttendanceRecord) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp)
    ) {
        Column(
            modifier = Modifier.padding(16.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text("Clock In: ${formatTime(record.clock_in)}")
                if (record.is_valid) {
                    Text("✓ Valid", color = Color(0xFF4CAF50))
                } else {
                    Text("✗ Invalid", color = Color(0xFFFF5722))
                }
            }
            
            record.clock_out?.let {
                Text("Clock Out: ${formatTime(it)}")
            }
            
            if (record.break_start != null) {
                Text(
                    "Break: ${formatTime(record.break_start)} - ${record.break_end?.let { formatTime(it) } ?: "Ongoing"}",
                    color = Color(0xFFFF9800)
                )
            }
        }
    }
}

private fun formatTime(dateString: String): String {
    return try {
        val inputFormat = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss.SSSSSS", Locale.getDefault())
        val outputFormat = SimpleDateFormat("HH:mm", Locale.getDefault())
        val date = inputFormat.parse(dateString)
        outputFormat.format(date ?: Date())
    } catch (e: Exception) {
        dateString
    }
}
