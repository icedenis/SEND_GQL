from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.utils import timezone
import uuid
from datetime import timedelta
from rest_framework_simplejwt.tokens import RefreshToken as JWTRefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from django.contrib.auth import authenticate
from drf_spectacular.utils import extend_schema
from drf_spectacular.types import OpenApiTypes
import random
import string
import requests
from ..models import User, RefreshToken, EmailVerification, UserProfile
from ..serializers import (
    LoginSerializer, UserSerializer, RegisterSerializer
)


class ApiRootView(APIView):
    permission_classes = [AllowAny]
    def get(self, request):
        return Response({
            'message': 'Authentication API',
            'endpoints': {
                'register': {
                    'url': '/api/auth/register/',
                    'method': 'POST',
                    'description': 'Register a new user'
                },
                'login': {
                    'url': '/api/auth/login/',
                    'method': 'POST',
                    'description': 'Log in and obtain access/refresh tokens'
                },
                'verify-email': {
                    'url': '/api/auth/verify-email/<token>/',
                    'method': 'GET',
                    'description': 'Verify user email with token'
                },
                'refresh-token': {
                    'url': '/api/auth/refresh-token/',
                    'method': 'POST',
                    'description': 'Refresh access token using refresh token'
                },
                'logout': {
                    'url': '/api/auth/logout/',
                    'method': 'POST',
                    'description': 'Log out and revoke refresh token'
                },
                'google-login': {
                    'url': '/api/auth/google/',
                    'method': 'POST',
                    'description': 'Log in with Google'
                }
            }
        })


class GoogleAuthView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    
    def post(self, request):
        token = request.data.get('token')
        device_id = request.data.get('device_id', 'google_device')  # Add device_id
        photo_url = request.data.get('photo_url')
        
        print('token: ', token)
        if not token:
            return Response({'error': 'ID token is required'}, status=status.HTTP_400_BAD_REQUEST)

        google_response = requests.get(f'https://oauth2.googleapis.com/tokeninfo?id_token={token}')
        print('google_response: ', google_response)
        if google_response.status_code != 200:
            return Response({'error': 'Invalid Google ID token'}, status=status.HTTP_401_UNAUTHORIZED)
        data = google_response.json()
        email = data.get('email')
        google_id = data.get('sub')
        name = data.get('name', '')
        email_verified = data.get('email_verified') == 'true'
        if not photo_url and data.get('picture'):
         photo_url = data.get('picture')

        print('email: ', email)
        print('google_id: ', google_id)
        print('name: ', name)
        print('email_verified: ', email_verified)
        print('photo_url: ', photo_url)

        if not email or not google_id or not email_verified:
            return Response({'error': 'Invalid Google user data'}, status=status.HTTP_400_BAD_REQUEST)

        # Find user by email or create a new one
        try:
            user = User.objects.get(email=email)
            # Update Google ID if not set
            if not user.google_id:
                user.google_id = google_id
                user.is_google = True
                user.save()
            if photo_url:
                try:
                    profile = UserProfile.objects.get(user=user)
                    profile.photo_url = photo_url
                    profile.save()
                except UserProfile.DoesNotExist:
                    # Create profile if it doesn't exist
                    UserProfile.objects.create(
                        user=user,
                        photo_url=photo_url,
                        country='',
                        language='en',
                        phone_number='',
                        registration_completed=True,
                        is_terms_accepted=True
                    )
        except User.DoesNotExist:
            # Create new user with Google info
            username = email.split('@')[0]  # Generate username from email

            # Check if username exists and make it unique if needed
            if User.objects.filter(username=username).exists():
                username = f"{username}_{str(uuid.uuid4())[:8]}"

            # Split name into first_name and last_name if possible
            name_parts = name.split(' ', 1)
            first_name = name_parts[0]
            last_name = name_parts[1] if len(name_parts) > 1 else ''
                
            # Create user with random password (they'll login via Google)
            random_password = ''.join(random.choices(string.ascii_letters + string.digits, k=12))

            # Use your create_user class method
            user = User.create_user(
                email=email,
                password=random_password,
                username=username,
                first_name=first_name,
                last_name=last_name,
                is_terms_accepted=False
            )
            
            # Set Google-specific fields
            user.google_id = google_id
            user.is_google = True
            user.save()

            # Create default user profile with basic info
            profile_data = {
                'country': '',
                'language': 'en',  # Default language
                'phone_number': '',
                'registration_completed': True,
                'is_terms_accepted': True,
                'photo_url': photo_url
            }
            UserProfile.objects.create(user=user, **profile_data)

        # Generate JWT tokens
        jwt_refresh = JWTRefreshToken.for_user(user)
        access_token = str(jwt_refresh.access_token)

        # Create database refresh token
        db_refresh_token = str(uuid.uuid4())
        RefreshToken.objects.create(
            token=db_refresh_token,
            user=user,
            expires_at=timezone.now() + timedelta(days=7),
            device_id=device_id
        )
        
        print('access_token: ', access_token)
        print('refresh_token: ', db_refresh_token)

        # Return user data using your UserSerializer
        return Response({
            'access_token': access_token,
            'refresh_token': db_refresh_token,
            'user': UserSerializer(user).data
        })

class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []  # No authentication needed for registration
    
    @extend_schema(
        request=RegisterSerializer,
        description="Register a new user account",
        responses={201: UserSerializer}
    )
    def post(self, request):
        try:
            serializer = RegisterSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            
            # Create the user with all dataa
            user = serializer.save()
            
            # Generate email verification token
            verification_token = str(uuid.uuid4())
            verification_code = ''.join(random.choices(string.digits, k=4))
            
            EmailVerification.objects.create(
                token=verification_token,
                user=user,
                expires_at=timezone.now() + timedelta(hours=24),
                code=verification_code
            )

            # Generate refresh token
            refresh_token = RefreshToken.objects.create(
                user=user,
                token=str(uuid.uuid4()),
                expires_at=timezone.now() + timedelta(days=30),
                device_id=request.data.get('device_id', 'default')
            )

            # Return user data and tokens
            return Response({
                'message': 'User registered successfully',
                'user': UserSerializer(user).data,
                'tokens': {
                    'refresh_token': refresh_token.token,
                    'access_token': str(uuid.uuid4()),  # Generate a new access token
                },
                'verification': {
                    'url': f"http://localhost:8000/api/auth/verify-email/{verification_token}",
                    'code': verification_code
                }
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            print(f"Registration error: {str(e)}")
            return Response({
                'error': f'Registration failed: {str(e)}'
            }, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []  # No authentication needed for login
    
    @extend_schema(
        request=LoginSerializer,
        description="Log in with email and password to obtain access and refresh tokens",
        responses={
            200: {
                "type": "object",
                "properties": {
                    "access_token": {"type": "string"},
                    "refresh_token": {"type": "string"},
                    "user": {"type": "object"}
                }
            },
            401: {"description": "Invalid credentials"}
        }
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        password = serializer.validated_data['password']
        device_id = serializer.validated_data['device_id']

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

        if not user.check_password(password):
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

        # Generate JWT tokens
        jwt_refresh = JWTRefreshToken.for_user(user)
        access_token = str(jwt_refresh.access_token)

        # Create database refresh token
        db_refresh_token = str(uuid.uuid4())
        RefreshToken.objects.create(
            token=db_refresh_token,
            user=user,
            expires_at=timezone.now() + timedelta(days=7),
            device_id=device_id
        )
        
        print('access_token: ', access_token)
        print('refresh_token: ', db_refresh_token)
        
        return Response({
            'access_token': access_token,
            'refresh_token': db_refresh_token,
            'user': UserSerializer(user).data
        })


class VerifyEmailView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []  # No authentication needed for email verification
    
    @extend_schema(
        description="Verify email with the token received via email",
        responses={
            200: {"description": "Email verified successfully"},
            400: {"description": "Invalid token, expired token, or already used token"}
        }
    )
    def get(self, request, token):
        try:
            verification = EmailVerification.objects.get(token=token)
            if verification.used:
                return Response({'error': 'Token already used'}, status=status.HTTP_400_BAD_REQUEST)
            if verification.expires_at < timezone.now():
                return Response({'error': 'Token expired'}, status=status.HTTP_400_BAD_REQUEST)

            # Mark token as used and user email as verified
            verification.used = True
            verification.save()
            
            user = verification.user
            user.is_email_verified = True
            user.save()
            
            return Response({'message': 'Email verified successfully'})
        except EmailVerification.DoesNotExist:
            return Response({'error': 'Invalid token'}, status=status.HTTP_400_BAD_REQUEST)


class RefreshTokenView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []  # No authentication needed for token refresh
    
    @extend_schema(
        request={
            "type": "object",
            "required": ["refresh_token", "device_id"],
            "properties": {
                "refresh_token": {"type": "string", "description": "The refresh token received from login"},
                "device_id": {"type": "string", "description": "The device ID used during login"}
            }
        },
        description="Refresh access token using a refresh token",
        responses={
            200: {
                "type": "object",
                "properties": {
                    "access_token": {"type": "string"},
                    "refresh_token": {"type": "string"}
                }
            },
            401: {"description": "Invalid or expired refresh token"}
        }
    )
    def post(self, request):
        refresh_token = request.data.get('refresh_token')
        device_id = request.data.get('device_id')

        try:
            # Find the refresh token in the database
            token_obj = RefreshToken.objects.get(token=refresh_token, device_id=device_id)
            
            # Validate token
            if token_obj.revoked or token_obj.expires_at < timezone.now():
                return Response({'error': 'Invalid or expired refresh token'}, status=status.HTTP_401_UNAUTHORIZED)

            # Create new JWT tokens
            user = token_obj.user
            jwt_refresh = JWTRefreshToken.for_user(user)
            new_access_token = str(jwt_refresh.access_token)
            
            # Create new database token
            new_db_refresh_token = str(uuid.uuid4())
            
            # Mark the old token as revoked (more secure approach)
            token_obj.revoked = True
            token_obj.save()
            
            # Create a new token record instead of updating the old one
            RefreshToken.objects.create(
                token=new_db_refresh_token,
                user=user,
                expires_at=timezone.now() + timedelta(days=7),
                device_id=device_id
            )

            return Response({
                'access_token': new_access_token,
                'refresh_token': new_db_refresh_token
            })
        except RefreshToken.DoesNotExist:
            return Response({'error': 'Invalid refresh token'}, status=status.HTTP_401_UNAUTHORIZED)


class LogoutView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []  # No authentication needed for logout
    
    @extend_schema(
        request={
            "type": "object",
            "required": ["refresh_token", "device_id"],
            "properties": {
                "refresh_token": {"type": "string", "description": "The refresh token to revoke"},
                "device_id": {"type": "string", "description": "The device ID associated with the token"}
            }
        },
        description="Logout and revoke the refresh token",
        responses={
            205: {"description": "Successfully logged out"},
            400: {"description": "Invalid token or missing required fields"}
        }
    )
    def post(self, request):
        refresh_token = request.data.get('refresh_token')
        device_id = request.data.get('device_id')
        
        if not refresh_token or not device_id:
            return Response(
                {'error': 'Both refresh_token and device_id are required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
            
        try:
            # Find and revoke the token
            token = RefreshToken.objects.get(token=refresh_token, device_id=device_id)
            token.revoked = True
            token.save()
            return Response(
                {'message': 'Successfully logged out'}, 
                status=status.HTTP_205_RESET_CONTENT
            )
        except RefreshToken.DoesNotExist:
            return Response(
                {'error': 'Invalid refresh token'}, 
                status=status.HTTP_400_BAD_REQUEST
            )