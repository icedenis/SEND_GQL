import graphene
from graphene_django import DjangoObjectType
from django.contrib.auth import get_user_model
from graphql_jwt.decorators import login_required
from .models import UserProfile, RefreshToken, EmailVerification
from graphql_jwt.shortcuts import create_refresh_token, get_token
from graphql_jwt.mixins import JSONWebTokenMixin
from django.utils import timezone
from datetime import timedelta
import uuid
from core.models import User

User = get_user_model()

class UserProfileType(DjangoObjectType):
    class Meta:
        model = UserProfile
        fields = ('id', 'user', 'phone_number', 'country', 'language',
                 'registration_completed', 'is_terms_accepted', 'created_at',
                 'updated_at', 'photo_url')
        interfaces = (graphene.relay.Node,)

class UserType(DjangoObjectType):
    profile = graphene.Field(UserProfileType)

    class Meta:
        model = User
        fields = ('id', 'email', 'name', 'first_name', 'last_name', 'created_at',
                 'is_staff', 'is_superuser', 'last_login', 'google_id', 'is_google',
                 'is_email_verified', 'is_terms_accepted')
        interfaces = (graphene.relay.Node,)

    def resolve_profile(self, info):
        return getattr(self, 'profile', None)

class RefreshTokenType(DjangoObjectType):
    class Meta:
        model = RefreshToken
        fields = ('id', 'user', 'token', 'device_id', 'created_at',
                 'expires_at', 'is_active')
        interfaces = (graphene.relay.Node,)

class EmailVerificationType(DjangoObjectType):
    class Meta:
        model = EmailVerification
        fields = ('id', 'token', 'user', 'expires_at', 'used', 'code')
        interfaces = (graphene.relay.Node,)

class AuthPayload(graphene.ObjectType):
    token = graphene.String()
    refresh_token = graphene.String()
    user = graphene.Field('core.schema.UserType')

class Register(graphene.Mutation):
    class Arguments:
        email = graphene.String(required=True)
        password = graphene.String(required=True)
        username = graphene.String(required=True)
        first_name = graphene.String(required=True)
        last_name = graphene.String()
        is_terms_accepted = graphene.Boolean()

    user = graphene.Field(UserType)
    token = graphene.String()
    refresh_token = graphene.String()

    def mutate(self, info, email, password, username, first_name, last_name=None, is_terms_accepted=False):
        if User.objects.filter(email=email).exists():
            raise Exception('User with this email already exists')

        user = User.create_user(
            email=email,
            password=password,
            username=username,
            first_name=first_name,
            last_name=last_name,
            is_terms_accepted=is_terms_accepted
        )

        token = get_token(user)

        refresh_token = RefreshToken.objects.create(
            user=user,
            token=str(uuid.uuid4()),
            device_id=info.context.META.get('HTTP_USER_AGENT', ''),
            expires_at=timezone.now() + timedelta(days=30)
        )

        return Register(user=user, token=token, refresh_token=refresh_token.token)

class Login(graphene.Mutation):
    class Arguments:
        email = graphene.String(required=True)
        password = graphene.String(required=True)

    user = graphene.Field(UserType)
    token = graphene.String()
    refresh_token = graphene.String()

    def mutate(self, info, email, password):
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise Exception('Invalid credentials')

        if not user.check_password(password):
            raise Exception('Invalid credentials')

        token = get_token(user)

        refresh_token = RefreshToken.objects.create(
            user=user,
            token=str(uuid.uuid4()),
            device_id=info.context.META.get('HTTP_USER_AGENT', ''),
            expires_at=timezone.now() + timedelta(days=30)
        )

        return Login(user=user, token=token, refresh_token=refresh_token.token)

class RefreshTokenMutation(graphene.Mutation):
    class Arguments:
        refresh_token = graphene.String(required=True)

    token = graphene.String()
    refresh_token = graphene.String()

    def mutate(self, info, refresh_token):
        try:
            token = RefreshToken.objects.get(token=refresh_token, is_active=True)
        except RefreshToken.DoesNotExist:
            raise Exception('Invalid refresh token')

        if not token.is_valid():
            raise Exception('Refresh token has expired')

        new_token = get_token(token.user)

        new_refresh_token = RefreshToken.objects.create(
            user=token.user,
            token=str(uuid.uuid4()),
            device_id=info.context.META.get('HTTP_USER_AGENT', ''),
            expires_at=timezone.now() + timedelta(days=30)
        )

        token.is_active = False
        token.save()

        return RefreshTokenMutation(token=new_token, refresh_token=new_refresh_token.token)

class Logout(graphene.Mutation):
    class Arguments:
        refresh_token = graphene.String(required=True)

    success = graphene.Boolean()

    def mutate(self, info, refresh_token):
        try:
            token = RefreshToken.objects.get(token=refresh_token, is_active=True)
            token.is_active = False
            token.save()
            return Logout(success=True)
        except RefreshToken.DoesNotExist:
            return Logout(success=False)

class AuthMutation(graphene.ObjectType):
    register = Register.Field()
    login = Login.Field()
    refresh_token = RefreshTokenMutation.Field()
    logout = Logout.Field()

class AuthQuery(graphene.ObjectType):
    me = graphene.Field(UserType)
    my_profile = graphene.Field(UserProfileType)
    my_refresh_tokens = graphene.List(RefreshTokenType)
    email_verification = graphene.Field(EmailVerificationType, token=graphene.String(required=True))

    def resolve_me(self, info):
        if not info.context.user.is_authenticated:
            return None
        return info.context.user

    def resolve_my_profile(self, info):
        if not info.context.user.is_authenticated:
            return None
        return getattr(info.context.user, 'profile', None)

    def resolve_my_refresh_tokens(self, info):
        if not info.context.user.is_authenticated:
            return []
        return RefreshToken.objects.filter(user=info.context.user, is_active=True)

    def resolve_email_verification(self, info, token):
        try:
            return EmailVerification.objects.get(token=token)
        except EmailVerification.DoesNotExist:
            return None
