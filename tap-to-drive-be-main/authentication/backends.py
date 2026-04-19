# authentication/backends.py
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.hashers import check_password
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework import exceptions
from django.conf import settings
from rest_framework_simplejwt.exceptions import TokenError


class EmailBackend(ModelBackend):
    """
    Custom backend to authenticate against email and hashed_password
    instead of username and password.
    """
    def authenticate(self, request, email=None, password=None):
        try:
            # Import User here to avoid circular import
            from .models import User
            try:
                user = User.objects.get(email=email)
                if check_password(password, user.hashed_password):
                    return user
            except User.DoesNotExist:
                return None
        except Exception as e:
            print(f"Authentication error: {str(e)}")
            return None

    def get_user(self, user_id):
        # Import User here to avoid circular import
        from .models import User
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None

class CustomJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        """
        Attempt to find and return a user using the given validated token.
        """
        try:
            user_id = validated_token['user_id']
        except KeyError:
            raise exceptions.AuthenticationFailed('Token contained no recognizable user identification')

        try:
            # Import User here to avoid circular import
            from .models import User
            user = User.objects.get(id=user_id)
            return user
        except User.DoesNotExist:
            raise exceptions.AuthenticationFailed('User not found', code='user_not_found')
    
    def authenticate(self, request):
        header = self.get_header(request)
        if header is None:
            return None

        raw_token = self.get_raw_token(header)
        if raw_token is None:
            return None

        try:
            validated_token = self.get_validated_token(raw_token)
            user = self.get_user(validated_token)
            return (user, validated_token)
        except TokenError as e:
            raise exceptions.AuthenticationFailed(str(e))
        except Exception as e:
            raise exceptions.AuthenticationFailed(f'Authentication error: {str(e)}')