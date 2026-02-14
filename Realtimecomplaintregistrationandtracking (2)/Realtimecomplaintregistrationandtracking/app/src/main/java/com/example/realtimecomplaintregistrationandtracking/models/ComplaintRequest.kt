package com.example.realtimecomplaintregistrationandtracking.models

data class ComplaintRequest(
    val title: String,
    val description: String,
    val department: Int,
    val date_of_event: String,
    val accused_Name: String,
    val accused_designation: String,
    val accused_organization: String,
    val accused_organization_address: String,
    val media_url: String? = null
)
