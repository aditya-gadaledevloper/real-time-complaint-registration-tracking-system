import firebase_admin
from firebase_admin import auth, credentials
from rest_framework import authentication, exceptions
from django.contrib.auth.models import User

cred = credentials.Certificate("complaint-app-fe4d2-firebase-adminsdk-fbsvc-a9a6841ea2.json")
firebase_admin.initialize_app(cred)

class FirebaseAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        token = request.headers.get('Authorization', '').split(' ').pop()
        if not token:
            return None
        try:
            decoded = auth.verify_id_token(token)
        except Exception:
            raise exceptions.AuthenticationFailed('Invalid Firebase token')
        uid = decoded['uid']
        email = decoded.get('email', f'{uid}@firebase.user')
        user, _ = User.objects.get_or_create(username=uid, defaults={'email': email})
        return (user, None)
