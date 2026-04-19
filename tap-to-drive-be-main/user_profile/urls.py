# user_profile/urls.py
from django.urls import path
from .views import ProfileMeView, ProfileUpdateView, ProfileDeletePhotoView, ProfileDeleteView

urlpatterns = [
    path('me/', ProfileMeView.as_view(), name='profile-me'),
    path('update/', ProfileUpdateView.as_view(), name='profile-update'),
    path('delete-photo/', ProfileDeletePhotoView.as_view(), name='profile-delete-photo'),
    path('delete/', ProfileDeleteView.as_view(), name='profile-delete'),
]