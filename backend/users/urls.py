from django.urls import path
from .views import RegisterView, CustomTokenObtainPairView, LogoutView

urlpatterns = [
    path('auth/register', RegisterView.as_view(), name='auth_register'),
    path('auth/login', CustomTokenObtainPairView.as_view(), name='auth_login'),
    path('auth/logout', LogoutView.as_view(), name='auth_logout'),
]
