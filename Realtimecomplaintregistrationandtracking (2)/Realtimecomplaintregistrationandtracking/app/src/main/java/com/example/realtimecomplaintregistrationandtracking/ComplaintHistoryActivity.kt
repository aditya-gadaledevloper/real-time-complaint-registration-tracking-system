package com.example.realtimecomplaintregistrationandtracking

import android.os.Bundle
import android.view.View
import android.widget.ProgressBar
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.example.realtimecomplaintregistrationandtracking.adapters.ComplaintAdapter
import com.example.realtimecomplaintregistrationandtracking.api.RetrofitClient
import com.example.realtimecomplaintregistrationandtracking.models.ComplaintResponse
import kotlinx.coroutines.launch
import androidx.swiperefreshlayout.widget.SwipeRefreshLayout
import retrofit2.Response

class ComplaintHistoryActivity : AppCompatActivity() {

    private lateinit var rvComplaints: RecyclerView
    private lateinit var adapter: ComplaintAdapter
    private lateinit var progressBar: ProgressBar
    private lateinit var swipeRefresh: SwipeRefreshLayout

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_complaint_history)

        rvComplaints = findViewById(R.id.rvComplaints)
        progressBar = findViewById(R.id.progressBar)
        swipeRefresh = findViewById(R.id.swipeRefresh)

        adapter = ComplaintAdapter(emptyList())
        rvComplaints.layoutManager = LinearLayoutManager(this)
        rvComplaints.adapter = adapter

        swipeRefresh.setOnRefreshListener {
            fetchComplaints()
        }

        fetchComplaints()
    }

    private fun fetchComplaints() {
        progressBar.visibility = View.VISIBLE
        lifecycleScope.launch {
            try {
                val response: Response<List<ComplaintResponse>> = RetrofitClient.api.getMyComplaints()
                progressBar.visibility = View.GONE
                swipeRefresh.isRefreshing = false

                if (response.isSuccessful) {
                    val list = response.body() ?: emptyList()
                    adapter.updateList(list)
                    if (list.isEmpty()) {
                        Toast.makeText(this@ComplaintHistoryActivity, "No complaints found", Toast.LENGTH_SHORT).show()
                    }
                } else {
                    Toast.makeText(this@ComplaintHistoryActivity, "Failed: ${response.code()}", Toast.LENGTH_LONG).show()
                }
            } catch (e: Exception) {
                progressBar.visibility = View.GONE
                swipeRefresh.isRefreshing = false
                Toast.makeText(this@ComplaintHistoryActivity, "Error: ${e.message}", Toast.LENGTH_LONG).show()
            }
        }
    }
}