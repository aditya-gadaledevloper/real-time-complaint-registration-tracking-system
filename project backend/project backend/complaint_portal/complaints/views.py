from django.shortcuts import render

# Create your views here.
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Complaint, Department
from .serializers import ComplaintSerializer, DepartmentSerializer
from .firebase_auth import FirebaseAuthentication
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import DepartmentAdmin
from django.http import HttpResponseForbidden
from .models import OfficerProfile

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Complaint
from .serializers import ComplaintSerializer

from django.shortcuts import redirect

from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import render, redirect
from .models import DepartmentAdmin

from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.core.files.storage import default_storage
import os
import uuid
from django.utils import timezone
from rest_framework import status
import logging
logger = logging.getLogger(__name__)

def custom_login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)

            # Redirect based on role
            if user.is_staff and not user.is_superuser:
                return redirect('officer_dashboard')
            elif DepartmentAdmin.objects.filter(user=user).exists():
                return redirect('department_admin_dashboard')
            else:
                return redirect('home')  # fallback

    else:
        form = AuthenticationForm()
    return render(request, 'registration/login.html', {'form': form})

from .validation.media_validator import validate_media
class ComplaintViewSet(viewsets.ModelViewSet):
    queryset = Complaint.objects.all().order_by('-created_at')
    serializer_class = ComplaintSerializer
    authentication_classes = [FirebaseAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        print("🔥 CREATE METHOD TRIGGERED")

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        complaint = serializer.save(citizen=request.user)

        print("📁 media_url:", complaint.media_url)

        if complaint.media_url:
            try:
                file_path = os.path.join(settings.MEDIA_ROOT, complaint.media_url)
                print("📂 File path:", file_path)

                result = validate_media(file_path)

                print("🧠 Validation:", result)

                complaint.flag = "valid" if result["valid"] else result["reason"]
                complaint.media_phash = result.get("phash")
                complaint.save(update_fields=["flag", "media_phash"])

                print("💾 DB Updated:", complaint.flag, complaint.media_phash)

            except Exception as e:
                print("❌ Media validation error:", e)
                complaint.flag = "processing_error"
                complaint.save(update_fields=["flag"])

        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)


    @action(detail=False, methods=['get'])
    def my(self, request):
        complaints = Complaint.objects.filter(citizen=request.user)
        serializer = self.get_serializer(complaints, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['patch'])
    def update_status(self, request, pk=None):
        complaint = self.get_object()
        if request.user.is_staff:
            complaint.status = request.data.get('status')
            complaint.save()
            return Response({'message': 'Status updated'})
        return Response({'error': 'Permission denied'}, status=403)
    

class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    authentication_classes = [FirebaseAuthentication]
    permission_classes = [permissions.IsAuthenticated]

def is_officer(user):
    return user.is_staff and not user.is_superuser

@login_required
@user_passes_test(is_officer)
def officer_dashboard(request):
    complaints = Complaint.objects.filter(officer=request.user)
    return render(request, 'officer_dashboard.html', {'complaints': complaints})
def home(request):
    return render(request, 'home.html')


@login_required
def department_admin_dashboard(request):
    try:
        dept_admin = DepartmentAdmin.objects.get(user=request.user)
    except DepartmentAdmin.DoesNotExist:
        return HttpResponseForbidden("You are not a department admin.")

    complaints = Complaint.objects.filter(department=dept_admin.department)
    officers = OfficerProfile.objects.filter(department=dept_admin.department)

    if request.method == "POST":
        complaint_id = request.POST.get("complaint_id")
        officer_id = request.POST.get("officer_id")

        try:
            complaint = complaints.get(id=complaint_id)
            officer = officers.get(id=officer_id)
            complaint.officer = officer.user  # assuming OfficerProfile links to User
            complaint.save()
        except (Complaint.DoesNotExist, OfficerProfile.DoesNotExist):
            pass  # Add error handling if needed

        return redirect("department_admin_dashboard")

    return render(request, "department_admin_dashboard.html", {
        "complaints": complaints,
        "officers": officers
    })

from .validation.duplicate import find_duplicate

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_complaint(request):
    print("Submit complaint view triggered")
    print("Raw body:", request.body)
    print("Parsed data:", request.data)

    data = request.data.copy()

    media_path = data.get('media_path')
    if media_path:
        data['media_url'] = media_path

    serializer = ComplaintSerializer(data=data)

    if serializer.is_valid():
        complaint = serializer.save(citizen=request.user)

        # ---------------- MEDIA VALIDATION ----------------
        print("🔥 Media validation started")

        if complaint.media_url:
            try:
                full_path = os.path.join(settings.MEDIA_ROOT, complaint.media_url)
                print("📂 Media Path:", full_path)

                result = validate_media(full_path)
                print("🧠 Validation Result:", result)

                complaint.flag = "valid" if result["valid"] else result["reason"]
                complaint.media_phash = result.get("phash")

                if complaint.media_phash:
                    existing_hashes = (
                        Complaint.objects
                        .exclude(id=complaint.id)
                        .exclude(media_phash__isnull=True)
                        .values_list("media_phash", flat=True)
                    )

                    is_dup, dup_hash, dist = find_duplicate(existing_hashes, complaint.media_phash)

                    if is_dup:
                        complaint.flag = f"duplicate (dist={dist})"

                

                complaint.save(update_fields=["flag", "media_phash"])

                print("💾 Media validation saved")

            except Exception as e:
                print("❌ Validation failed:", str(e))
                complaint.flag = "processing_error"
                complaint.save(update_fields=["flag"])

        return Response({'message': 'Complaint submitted successfully'}, status=201)

    print("Errors:", serializer.errors)
    return Response(serializer.errors, status=400)

import mimetypes
import uuid
import os
from django.core.files.storage import default_storage
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def upload_media(request):
    if request.method == 'POST' and request.FILES.get('media'):
        media = request.FILES['media']

        # Detect real MIME type
        mime_type = media.content_type  # image/jpeg, video/mp4, audio/mpeg

        # Guess correct extension
        ext = mimetypes.guess_extension(mime_type)

        if not ext:
            ext = os.path.splitext(media.name)[1]

        filename = f"{uuid.uuid4()}{ext}"

        path = default_storage.save(f"complaints/{filename}", media)

        return JsonResponse({
            'status': 'success',
            'media_path': path,
            'mime': mime_type
        })

    return JsonResponse({'status': 'error', 'message': 'No media provided'})

@api_view(['POST'])
def test_view(request):
    print("Test view triggered")
    return Response({'message': 'POST works!'})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_my_complaints(request):
    complaints = Complaint.objects.filter(citizen=request.user)
    serializer = ComplaintSerializer(complaints, many=True)
    return Response(serializer.data)


@login_required
@user_passes_test(is_officer)
def update_complaint_status(request, complaint_id):
    if request.method == "POST":
        try:
            complaint = Complaint.objects.get(id=complaint_id, officer=request.user)
            new_status = request.POST.get("status")

            if new_status in ["Pending", "In Progress", "Resolved"]:
                complaint.status = new_status
                complaint.save()

                from .utils.notify import notify_citizen
                notify_citizen(
                    complaint,
                    "Complaint Status Updated",
                    f"Your complaint '{complaint.title}' is now {new_status}"
                )

        except Complaint.DoesNotExist:
            pass

    return redirect("officer_dashboard")



@login_required
@user_passes_test(is_officer)
def officer_approve_complaint(request, complaint_id):
    if request.method == "POST":
        try:
            complaint = Complaint.objects.get(
                id=complaint_id,
                officer=request.user,
                officer_approved=False
            )

            complaint.officer_approved = True
            complaint.approved_by_officer_at = timezone.now()
            complaint.save()

            from .utils.notify import notify_citizen
            notify_citizen(
                complaint,
                "Complaint Verified",
                "Your complaint has been verified by officer and forwarded to department admin."
            )

        except Complaint.DoesNotExist:
            pass

    return redirect("officer_dashboard")


def is_dept_admin(user):
    return user.is_authenticated and DepartmentAdmin.objects.filter(user=user).exists()



@login_required
@user_passes_test(is_dept_admin)
def admin_approve_complaint(request, complaint_id):
    if request.method == "POST":
        try:
            complaint = Complaint.objects.get(
                id=complaint_id,
                officer_approved=True,
                admin_approved=False
            )

            complaint.admin_approved = True
            complaint.approved_by_admin_at = timezone.now()
            complaint.status = "Resolved"
            complaint.save()

            from .utils.notify import notify_citizen
            notify_citizen(
                complaint,
                "Complaint Approved",
                "Your complaint has been fully approved and finalized."
            )

        except Complaint.DoesNotExist:
            pass

    return redirect("department_admin_dashboard")



#sends media to preview
from django.http import FileResponse
from django.conf import settings
import os

def media_file(request, path):
    full_path = os.path.join(settings.MEDIA_ROOT, path)
    response = FileResponse(open(full_path, 'rb'))
    response["X-Frame-Options"] = "SAMEORIGIN"
    return response

from .models import UserDevice

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def save_fcm_token(request):
    token = request.data.get("fcm_token")

    if not token:
        return Response({"error": "FCM token required"}, status=400)

    UserDevice.objects.update_or_create(
        user=request.user,
        fcm_token=token,
        defaults={"device_type": "android"}
    )

    return Response({"status": "Token saved"})


from django.template.loader import get_template
from xhtml2pdf import pisa
from django.http import HttpResponse



@login_required
def download_complaints_pdf(request):
    user = request.user

    complaints = Complaint.objects.all().order_by('-created_at')

    # If officer → show only his complaints
    if hasattr(user, 'officerprofile'):
        complaints = complaints.filter(officer=user)

    # If department admin → show only department complaints
    try:
        dept_admin = DepartmentAdmin.objects.get(user=user)
        complaints = complaints.filter(department=dept_admin.department)
    except DepartmentAdmin.DoesNotExist:
        pass

    template = get_template("reports/complaints_report.html")

    html = template.render({
        "complaints": complaints,
        "user": user,
        "generated_on": timezone.now(),
    })

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="complaints_report.pdf"'

    pisa.CreatePDF(html, dest=response)

    return response


from complaints.validation.media_processor import start_media_processing

