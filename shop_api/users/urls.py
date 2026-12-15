from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.RegisterAPIView.as_view(), name='user-register'),
    path('confirm/', views.ConfirmUserAPIView.as_view(), name='user-confirm'),
    path('login/', views.LoginAPIView.as_view(), name='user-login'),
]