from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_api_view, name='user-register'),
    path('confirm/', views.confirm_user_api_view, name='user-confirm'),
    path('login/', views.login_api_view, name='user-login'),
]