package com.example.realtimecomplaintregistrationandtracking

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Intent
import android.os.Build
import androidx.core.app.NotificationCompat
import com.example.realtimecomplaintregistrationandtracking.api.RetrofitClient
import com.google.firebase.messaging.FirebaseMessagingService
import com.google.firebase.messaging.RemoteMessage

class MyFirebaseMessagingService : FirebaseMessagingService() {

    override fun onMessageReceived(message: RemoteMessage) {

        val title = message.notification?.title ?: "Complaint Update"
        val body = message.notification?.body ?: "Status changed"

        val complaintId = message.data["complaint_id"]

        showNotification(title, body, complaintId)
    }

    override fun onNewToken(token: String) {
        sendTokenToBackend(token)
    }

    private fun showNotification(title: String, body: String, complaintId: String?) {

        val intent = if (complaintId != null)
            Intent(this, ComplaintHistoryActivity::class.java).apply {
                //putExtra("complaint_id", complaintId)
            }
        else
            Intent(this, MainActivity::class.java)

        intent.flags = Intent.FLAG_ACTIVITY_CLEAR_TOP

        val pendingIntent = PendingIntent.getActivity(
            this, 0, intent,
            PendingIntent.FLAG_ONE_SHOT or PendingIntent.FLAG_IMMUTABLE
        )

        val channelId = "complaint_updates"

        val builder = NotificationCompat.Builder(this, channelId)
            .setSmallIcon(R.drawable.ic_notification)
            .setContentTitle(title)
            .setContentText(body)
            .setAutoCancel(true)
            .setContentIntent(pendingIntent)

        val manager = getSystemService(NOTIFICATION_SERVICE) as NotificationManager

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = NotificationChannel(
                channelId,
                "Complaint Updates",
                NotificationManager.IMPORTANCE_HIGH
            )
            manager.createNotificationChannel(channel)
        }

        manager.notify(System.currentTimeMillis().toInt(), builder.build())
    }

    private fun sendTokenToBackend(token: String) {
        RetrofitClient.api.saveFcmToken(mapOf("fcm_token" to token))
            .enqueue(object : retrofit2.Callback<okhttp3.ResponseBody> {
                override fun onResponse(call: retrofit2.Call<okhttp3.ResponseBody>, response: retrofit2.Response<okhttp3.ResponseBody>) {}

                override fun onFailure(call: retrofit2.Call<okhttp3.ResponseBody>, t: Throwable) {}
            })
    }
}