package com.example.realtimecomplaintregistrationandtracking.adapters

import android.graphics.Color
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.TextView
import androidx.recyclerview.widget.RecyclerView
import com.example.realtimecomplaintregistrationandtracking.R
import com.example.realtimecomplaintregistrationandtracking.models.ComplaintResponse

class ComplaintAdapter(
    private var items: List<ComplaintResponse>
) : RecyclerView.Adapter<ComplaintAdapter.VH>() {

    inner class VH(itemView: View) : RecyclerView.ViewHolder(itemView) {
        val tvTitle: TextView = itemView.findViewById(R.id.tvTitle)
        val tvStatus: TextView = itemView.findViewById(R.id.tvStatus)
        val tvDepartment: TextView = itemView.findViewById(R.id.tvDepartment)
        val tvDateEvent: TextView = itemView.findViewById(R.id.tvDateEvent)
        val tvDescription: TextView = itemView.findViewById(R.id.tvDescription)
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): VH {
        val view = LayoutInflater.from(parent.context)
            .inflate(R.layout.item_complaint, parent, false)
        return VH(view)
    }

    override fun onBindViewHolder(holder: VH, position: Int) {
        val c = items[position]
        holder.tvTitle.text = c.title
        holder.tvDepartment.text = "Dept: ${c.department}"
        holder.tvDateEvent.text = "Event Date: ${c.date_of_event} • Submitted: ${c.created_at}"
        holder.tvDescription.text = c.description

        // ✅ Set status text + color
        holder.tvStatus.text = "Status: ${c.status}"
        when (c.status.lowercase()) {
            "pending" -> holder.tvStatus.setTextColor(Color.parseColor("#FFA500")) // orange
            "in progress" -> holder.tvStatus.setTextColor(Color.parseColor("#1E90FF")) // blue
            "resolved" -> holder.tvStatus.setTextColor(Color.parseColor("#008000")) // green
            else -> holder.tvStatus.setTextColor(Color.GRAY)
        }
    }

    override fun getItemCount(): Int = items.size

    fun updateList(newItems: List<ComplaintResponse>) {
        items = newItems
        notifyDataSetChanged()
    }
}