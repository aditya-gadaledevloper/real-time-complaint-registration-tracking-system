package com.example.realtimecomplaintregistrationandtracking

import android.app.DatePickerDialog
import android.net.Uri
import android.os.Bundle
import android.view.View
import android.widget.*
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import com.example.realtimecomplaintregistrationandtracking.api.RetrofitClient
import com.example.realtimecomplaintregistrationandtracking.models.ComplaintRequest
import com.google.firebase.auth.FirebaseAuth
import kotlinx.coroutines.launch
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.MultipartBody
import okhttp3.RequestBody
import okhttp3.RequestBody.Companion.asRequestBody
import okhttp3.RequestBody.Companion.toRequestBody
import java.io.File
import java.util.*

class ComplaintFormActivity : AppCompatActivity() {

    private lateinit var titleEdit: EditText
    private lateinit var descEdit: EditText
   // private lateinit var deptEdit: EditText
    private lateinit var dateEdit: EditText
    private lateinit var submitBtn: Button
    private lateinit var accusedNameEdit: EditText
    private lateinit var accusedDesignationEdit: EditText
    private lateinit var accusedOrganizationEdit: EditText
    private lateinit var accusedOrganizationAddressEdit: EditText

    private lateinit var spinnerDepartment: Spinner



    val departmentMap = mapOf(
        "Street Light" to 2,
        "Human Rights" to 3
    )

    private lateinit var btnSelectMedia: Button
    private lateinit var mediaPreview: ImageView
    private var selectedMediaUri: Uri? = null
    private var uploadedMediaPath: String? = null

    private val pickMediaLauncher = registerForActivityResult(
        ActivityResultContracts.GetContent()
    ) { uri: Uri? ->
        uri?.let {
            selectedMediaUri = it
            mediaPreview.setImageURI(it)
            mediaPreview.visibility = View.VISIBLE
            uploadMediaToServer(it)
        }
    }


    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_complaint_form)

        spinnerDepartment = findViewById(R.id.spinnerDepartment)



        val departmentNames = departmentMap.keys.toList()
        val adapter = ArrayAdapter(this, android.R.layout.simple_spinner_item, departmentNames)
        adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item)
        spinnerDepartment.adapter = adapter
        titleEdit = findViewById(R.id.etTitle)
        descEdit = findViewById(R.id.etDescription)
        accusedNameEdit = findViewById(R.id.etAccusedName)
        accusedDesignationEdit = findViewById(R.id.etAccusedDesignation)
        accusedOrganizationEdit = findViewById(R.id.etAccusedOrganization)
        accusedOrganizationAddressEdit = findViewById(R.id.etAccusedOrganizationAddress)

        btnSelectMedia = findViewById(R.id.btnSelectMedia)
        mediaPreview = findViewById(R.id.mediaPreview)


        btnSelectMedia.setOnClickListener {
            pickMediaLauncher.launch("*/*")
        }



        // deptEdit = findViewById(R.id.etDepartment)

        dateEdit = findViewById(R.id.etDate)
        submitBtn = findViewById(R.id.btnSubmit)

        dateEdit.setOnClickListener {
            val c = Calendar.getInstance()
            DatePickerDialog(this, { _, y, m, d ->
                dateEdit.setText("$y-${m + 1}-$d")
            }, c.get(Calendar.YEAR), c.get(Calendar.MONTH), c.get(Calendar.DAY_OF_MONTH)).show()
        }


        submitBtn.setOnClickListener {
            submitComplaint()
        }
    }

    private fun submitComplaint() {
        val title = titleEdit.text.toString()
        val desc = descEdit.text.toString()
        val selectedDeptName = spinnerDepartment.selectedItem.toString()
        val deptId = departmentMap[selectedDeptName] ?: 0
        val accusedName = accusedNameEdit.text.toString()
        val accusedDesignation = accusedDesignationEdit.text.toString()
        val accusedOrganization = accusedOrganizationEdit.text.toString()
        val accusedOrganizationAddress = accusedOrganizationAddressEdit.text.toString()

        // val dept = deptEdit.text.toString()
        val date = dateEdit.text.toString()

        if (title.isEmpty() || desc.isEmpty() || deptId == 0 || date.isEmpty() ||
            accusedName.isEmpty() || accusedDesignation.isEmpty() ||
            accusedOrganization.isEmpty() || accusedOrganizationAddress.isEmpty()) {

            Toast.makeText(this, "All fields required", Toast.LENGTH_SHORT).show()
            return
        }


        val complaint = ComplaintRequest(
            title, desc, deptId, date,
            accusedName, accusedDesignation,
            accusedOrganization, accusedOrganizationAddress,
            uploadedMediaPath

        )


        lifecycleScope.launch {
            try {
                val response = RetrofitClient.api.submitComplaint(complaint)

                if (response.isSuccessful) {
                    Toast.makeText(this@ComplaintFormActivity, "Complaint Submitted", Toast.LENGTH_LONG).show()
                    finish()
                } else {
                    Toast.makeText(this@ComplaintFormActivity, "Failed: ${response.code()}", Toast.LENGTH_LONG).show()
                }
            } catch (e: Exception) {
                Toast.makeText(this@ComplaintFormActivity, "Error: ${e.message}", Toast.LENGTH_LONG).show()
            }
        }
    }

    private fun uploadMediaToServer(uri: Uri) {
        val file = File(getRealPathFromUri(uri))

        // Detect actual MIME type dynamically
        val mimeType = contentResolver.getType(uri) ?: "application/octet-stream"
        val requestFile = file.asRequestBody(mimeType.toMediaTypeOrNull())

        val body = MultipartBody.Part.createFormData("media", file.name, requestFile)

        lifecycleScope.launch {
            try {
                val response = RetrofitClient.api.uploadMedia(body)
                if (response.isSuccessful) {
                    uploadedMediaPath = response.body()?.media_path
                    Toast.makeText(this@ComplaintFormActivity, "Media uploaded", Toast.LENGTH_SHORT).show()
                } else {
                    Toast.makeText(this@ComplaintFormActivity, "Media upload failed", Toast.LENGTH_SHORT).show()
                }
            } catch (e: Exception) {
                Toast.makeText(this@ComplaintFormActivity, "Upload error: ${e.message}", Toast.LENGTH_SHORT).show()
            }
        }
    }

    private fun getRealPathFromUri(uri: Uri): String {
        val inputStream = contentResolver.openInputStream(uri)
            ?: throw IllegalStateException("Unable to open URI stream")

        val fileName = UUID.randomUUID().toString() + ".jpg"
        val file = File(cacheDir, fileName)

        inputStream.use { input ->
            file.outputStream().use { output ->
                input.copyTo(output)
            }
        }
        return file.path
    }


}