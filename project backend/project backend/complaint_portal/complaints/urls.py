from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ComplaintViewSet, DepartmentViewSet
from .views import officer_dashboard
from .views import department_admin_dashboard
from .views import submit_complaint, test_view
from .views import get_my_complaints, update_complaint_status
from .views import upload_media
from .views import officer_approve_complaint
from .views import admin_approve_complaint
from .views import save_fcm_token
from .views import download_complaints_pdf


router = DefaultRouter()
router.register(r'complaints', ComplaintViewSet)
router.register(r'departments', DepartmentViewSet)

urlpatterns = [
    path('complaints/create/', submit_complaint, name='submit_complaint'),
    path('', include(router.urls)),
    path('test/', test_view),
    path('dashboard/', officer_dashboard, name='officer_dashboard'),
    path('upload-media/', upload_media, name='upload-media'),

    path('complaints/my/', get_my_complaints, name='get_my_complaints'),
    path('department-dashboard/', department_admin_dashboard, name='department_admin_dashboard'),
    path('officer/update-status/<int:complaint_id>/', update_complaint_status, name='update_complaint_status'),
    
    path('officer/approve/<int:complaint_id>/', officer_approve_complaint, name='officer_approve_complaint'),
    path('admin/approve/<int:complaint_id>/', admin_approve_complaint, name='admin_approve_complaint'),

    path('save-fcm-token/', save_fcm_token, name='save_fcm_token'),
    path("reports/complaints/pdf/", download_complaints_pdf, name="complaints_pdf"),





]
