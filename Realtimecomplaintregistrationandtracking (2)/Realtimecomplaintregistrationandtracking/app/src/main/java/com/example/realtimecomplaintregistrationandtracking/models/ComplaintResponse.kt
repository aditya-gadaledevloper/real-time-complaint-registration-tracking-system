package com.example.realtimecomplaintregistrationandtracking.models

data class ComplaintResponse(
    val id: Int,
    val title: String,
    val description: String,
    val department: String,
    val date_of_event: String,
    val created_at: String,
    val status: String,
    val firebase_uid: String? = null,
    val image: String? = null
)