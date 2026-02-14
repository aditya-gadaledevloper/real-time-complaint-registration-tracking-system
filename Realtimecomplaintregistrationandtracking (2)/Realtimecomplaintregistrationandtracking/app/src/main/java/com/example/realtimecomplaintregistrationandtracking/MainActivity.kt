package com.example.realtimecomplaintregistrationandtracking

import android.content.Intent
import android.os.Bundle
import android.util.Log
import android.widget.Button
import android.widget.TextView
import android.widget.Toast
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import com.example.realtimecomplaintregistrationandtracking.api.RetrofitClient
import com.google.firebase.FirebaseApp
import com.google.firebase.auth.FirebaseAuth
import com.google.firebase.messaging.FirebaseMessaging
import com.karumi.dexter.Dexter
import com.karumi.dexter.PermissionToken
import com.karumi.dexter.listener.PermissionDeniedResponse
import com.karumi.dexter.listener.PermissionGrantedResponse
import com.karumi.dexter.listener.single.PermissionListener


class MainActivity : AppCompatActivity() {
    private lateinit var btnLogout: Button
    private lateinit var btnRegisterComplaint: Button
    private lateinit var btnComplaintHistory: Button
    private lateinit var tvDisplayName: TextView
    private lateinit var auth: FirebaseAuth




    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        auth = FirebaseAuth.getInstance()

        btnLogout = findViewById(R.id.btnLogout)
        btnRegisterComplaint = findViewById(R.id.btnRegisterComplaint)
        btnComplaintHistory = findViewById(R.id.btnComplaintHistory)
        tvDisplayName = findViewById<TextView>(R.id.tvDisplayName)
        btnLogout.setOnClickListener {
            auth.signOut()
            val intent = Intent(this, LoginActivity::class.java)
            intent.flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK
            startActivity(intent)
            finish()
        }

        btnRegisterComplaint.setOnClickListener {
            startActivity(Intent(this, ComplaintFormActivity::class.java))
        }

        btnComplaintHistory.setOnClickListener {
            startActivity(Intent(this, ComplaintHistoryActivity::class.java))
        }
        FirebaseAuth.getInstance().currentUser?.getIdToken(false)
            ?.addOnSuccessListener { result ->
                val token = result.token
                Log.d("FirebaseToken", "Token: $token")
            }
            ?.addOnFailureListener { e ->
                Log.e("FirebaseToken", "Error getting token", e)
            }

        permission()

        FirebaseMessaging.getInstance().token
            .addOnSuccessListener { token ->
                RetrofitClient.api.saveFcmToken(
                    mapOf("fcm_token" to token)
                ).enqueue(object : retrofit2.Callback<okhttp3.ResponseBody> {
                    override fun onResponse(
                        call: retrofit2.Call<okhttp3.ResponseBody>,
                        response: retrofit2.Response<okhttp3.ResponseBody>
                    ) {}

                    override fun onFailure(
                        call: retrofit2.Call<okhttp3.ResponseBody>,
                        t: Throwable
                    ) {}
                })

            }

        val user = auth.currentUser

        tvDisplayName.text = if (user != null && user.isAnonymous) {
            "Guest"
        } else if (user != null && !user.email.isNullOrEmpty()) {
            user.email
        } else {
            "User"
        }


    }
    fun permission(){
        Dexter.withContext(this).withPermission(android.Manifest.permission.READ_EXTERNAL_STORAGE).withListener(
            object : PermissionListener {
                override fun onPermissionGranted(p0: PermissionGrantedResponse?) {

                }

                override fun onPermissionDenied(p0: PermissionDeniedResponse?) {

                }

                override fun onPermissionRationaleShouldBeShown(permission: com.karumi.dexter.listener.PermissionRequest, token: PermissionToken
                ) {
                    token.continuePermissionRequest()
                }

            }).check()

    }


}