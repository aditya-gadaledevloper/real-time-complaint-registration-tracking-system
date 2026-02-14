from django.contrib import admin

# Register your models here.

from .models import DepartmentAdmin, Complaint

from django.contrib import admin
from .models import Department, DepartmentAdmin

@admin.register(Department)
class DepartmentAdminModel(admin.ModelAdmin):
    list_display = ['name']

@admin.register(DepartmentAdmin)
class DepartmentAdminUserModel(admin.ModelAdmin):
    list_display = ['user', 'department']


from .models import OfficerProfile
admin.site.register(OfficerProfile)

@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ['title', 'status', 'department', 'date_of_event', 'citizen', 'officer']
    list_filter = ['status', 'department', 'date_of_event']
    search_fields = ['title', 'description', 'accused_name', 'accused_organization']
    ordering = ['-date_of_event']