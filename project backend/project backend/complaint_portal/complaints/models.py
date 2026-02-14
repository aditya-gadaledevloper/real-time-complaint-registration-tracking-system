from django.db import models


from django.contrib.auth.models import User
from django.contrib.auth.models import AbstractUser

class Department(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class UserDevice(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    fcm_token = models.CharField(max_length=255, unique=True)
    device_type = models.CharField(max_length=20, default="android")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.device_type}"





class Complaint(models.Model):
    STATUS_CHOICES = [('Pending', 'Pending'), ('In Progress', 'In Progress'), ('Resolved', 'Resolved')]
    title = models.CharField(max_length=200)
    description = models.TextField()
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    date_of_event = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    citizen = models.ForeignKey(User, on_delete=models.CASCADE, related_name='complaints')
    officer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_complaints')
    accused_name = models.CharField(max_length=100,blank=True,null=True)
    accused_designation = models.CharField(max_length=100, blank=True, null=True)
    accused_organization = models.CharField(max_length=150, blank=True, null=True)
    accused_organization_address = models.CharField(max_length=500, blank=True, null=True)
    media_url = models.CharField(max_length=255, null=True, blank=True)

    officer_approved = models.BooleanField(default=False)
    admin_approved = models.BooleanField(default=False)

    approved_by_officer_at = models.DateTimeField(null=True, blank=True)
    approved_by_admin_at = models.DateTimeField(null=True, blank=True)
    media_phash = models.CharField(max_length=64, blank=True, null=True)
    flag = models.CharField(max_length=50, blank=True, null=True)
    #fcm_token = models.CharField(max_length=255, blank=True, null=True)



class DepartmentAdmin(models.Model):  
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)


class OfficerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.user.username} - {self.department.name}"
class CitizenProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='citizenprofile')

    def __str__(self):
        return self.user.username