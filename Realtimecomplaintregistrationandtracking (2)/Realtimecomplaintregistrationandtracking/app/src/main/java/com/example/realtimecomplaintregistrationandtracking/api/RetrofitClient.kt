package com.example.realtimecomplaintregistrationandtracking.api

import android.util.Log
import com.google.firebase.auth.FirebaseAuth
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.tasks.await
import okhttp3.Interceptor
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory

object RetrofitClient {
    private const val BASE_URL = "http://10.74.122.117:8000/api/"

    // suspend function to fetch token
    private suspend fun getToken(): String? {
        val user = FirebaseAuth.getInstance().currentUser
        return user?.getIdToken(false)?.await()?.token
    }

    // Proper interceptor using runBlocking (safe for background thread)
    private val client = OkHttpClient.Builder()
        .addInterceptor { chain ->
            val user = FirebaseAuth.getInstance().currentUser
            var token: String? = null

            if (user != null) {
                runBlocking {
                    try {
                        //  Force refresh the ID token to ensure it’s valid
                        val result = user.getIdToken(true).await()
                        token = result.token
                    } catch (e: Exception) {
                        Log.e("FirebaseToken", "Failed to fetch token: ${e.message}")
                    }
                }
            } else {
                Log.w("FirebaseToken", "No logged-in user — token is null")
            }

            val newRequest = chain.request().newBuilder().apply {
                if (!token.isNullOrEmpty()) addHeader("Authorization", "Bearer $token")
            }.build()

            chain.proceed(newRequest)
        }
        .build()


    val api: ApiService by lazy {
        Retrofit.Builder()
            .baseUrl(BASE_URL)
            .client(client)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
            .create(ApiService::class.java)
    }
}
