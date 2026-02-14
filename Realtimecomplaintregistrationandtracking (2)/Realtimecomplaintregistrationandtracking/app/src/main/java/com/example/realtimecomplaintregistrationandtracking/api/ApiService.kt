package com.example.realtimecomplaintregistrationandtracking.api

import com.example.realtimecomplaintregistrationandtracking.models.ComplaintRequest
import com.example.realtimecomplaintregistrationandtracking.models.ComplaintResponse
import com.example.realtimecomplaintregistrationandtracking.models.MediaUploadResponse

import okhttp3.MultipartBody
import okhttp3.ResponseBody
import retrofit2.Call
import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.Multipart
import retrofit2.http.POST
import retrofit2.http.Part
import retrofit2.http.GET

interface ApiService {
   /* @Multipart
    @POST("complaints/create/")
    suspend fun submitComplaint(
        @Part("title") title: RequestBody,
        @Part("description") description: RequestBody,
        @Part("department") department: RequestBody,
        @Part("date_of_event") dateOfEvent: RequestBody,
        @Part image: MultipartBody.Part? = null
    ): Response<ComplaintResponse>
    */
    @POST("complaints/create/")
    suspend fun submitComplaint(@Body complaint: ComplaintRequest): Response<ComplaintResponse>

    @GET("complaints/my/")
    suspend fun getMyComplaints(): Response<List<ComplaintResponse>>

    @Multipart
    @POST("upload-media/")
    suspend fun uploadMedia(@Part media: MultipartBody.Part): Response<MediaUploadResponse>

 @POST("save-fcm-token/")
 fun saveFcmToken(
  @Body body: Map<String, String>
 ): Call<ResponseBody>
}