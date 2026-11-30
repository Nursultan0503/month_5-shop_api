from django.urls import path
from . import views

urlpatterns = [
    path('categories/', views.category_list_api_view, name='category-list'),
    path('categories/<int:id>/', views.category_detail_api_view, name='category-detail'),
    path('products/', views.product_list_api_view, name='product-list'),
    path('products/reviews/', views.product_list_with_reviews_api_view, name='product-list-reviews'),
    path('products/<int:id>/', views.product_detail_api_view, name='product-detail'),
    path('reviews/', views.review_list_api_view, name='review-list'),
    path('reviews/<int:id>/', views.review_detail_api_view, name='review-detail'),
]
