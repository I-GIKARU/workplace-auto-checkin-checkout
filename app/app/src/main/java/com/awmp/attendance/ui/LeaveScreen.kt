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
import com.awmp.attendance.data.LeaveBalance
import com.awmp.attendance.data.LeaveRequestResponse

@Composable
fun LeaveScreen(
    onSubmitLeave: (String, String, String, String) -> Unit,
    onBack: () -> Unit,
    leaveBalance: LeaveBalance?,
    leaveRequests: List<LeaveRequestResponse>,
    isLoading: Boolean = false
) {
    var leaveType by remember { mutableStateOf("vacation") }
    var startDate by remember { mutableStateOf("") }
    var endDate by remember { mutableStateOf("") }
    var reason by remember { mutableStateOf("") }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(16.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text("Leave Management", style = MaterialTheme.typography.headlineSmall)
            TextButton(onClick = onBack) { Text("Back") }
        }

        Spacer(modifier = Modifier.height(16.dp))

        // Leave Balance
        leaveBalance?.let { balance ->
            Card(modifier = Modifier.fillMaxWidth()) {
                Column(modifier = Modifier.padding(16.dp)) {
                    Text("Leave Balance", style = MaterialTheme.typography.titleMedium)
                    Text("Vacation: ${balance.vacation_days} days")
                    Text("Sick: ${balance.sick_days} days")
                    Text("Personal: ${balance.personal_days} days")
                }
            }
        }

        Spacer(modifier = Modifier.height(16.dp))

        // Submit Leave Request
        Card(modifier = Modifier.fillMaxWidth()) {
            Column(modifier = Modifier.padding(16.dp)) {
                Text("Submit Leave Request", style = MaterialTheme.typography.titleMedium)
                
                OutlinedTextField(
                    value = startDate,
                    onValueChange = { startDate = it },
                    label = { Text("Start Date (YYYY-MM-DD)") },
                    modifier = Modifier.fillMaxWidth()
                )
                
                OutlinedTextField(
                    value = endDate,
                    onValueChange = { endDate = it },
                    label = { Text("End Date (YYYY-MM-DD)") },
                    modifier = Modifier.fillMaxWidth()
                )
                
                OutlinedTextField(
                    value = reason,
                    onValueChange = { reason = it },
                    label = { Text("Reason") },
                    modifier = Modifier.fillMaxWidth()
                )
                
                Button(
                    onClick = { onSubmitLeave(leaveType, startDate, endDate, reason) },
                    enabled = !isLoading && startDate.isNotEmpty() && endDate.isNotEmpty(),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Text("Submit Request")
                }
            }
        }

        Spacer(modifier = Modifier.height(16.dp))

        // Leave Requests History
        Text("Leave Requests", style = MaterialTheme.typography.titleMedium)
        LazyColumn {
            items(leaveRequests) { request ->
                Card(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 4.dp)
                ) {
                    Column(modifier = Modifier.padding(16.dp)) {
                        Text("${request.leave_type.uppercase()}: ${request.start_date} to ${request.end_date}")
                        Text("Status: ${request.status}", color = when(request.status) {
                            "approved" -> Color.Green
                            "rejected" -> Color.Red
                            else -> Color(0xFFFF9800)
                        })
                        Text("Reason: ${request.reason}")
                    }
                }
            }
        }
    }
}
