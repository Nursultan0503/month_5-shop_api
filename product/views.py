from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Category, Product, Review
from .serializers import (
    CategorySerializer,
    ProductSerializer,
    ProductWithReviewsSerializer,
    ReviewSerializer,
)


# --- Категории ---
@api_view(['GET', 'POST'])
def category_list_api_view(request):
    if request.method == 'GET':
    	categories = Category.objects.annotate(products_count=Count('products'))
    	serializer = CategorySerializer(categories, many=True)
    	return Response(serializer.data, status=status.HTTP_200_OK)

    serializer = CategorySerializer(data=request.data)
    if serializer.is_valid():
        category = serializer.save()
        category_with_count = (
            Category.objects.annotate(products_count=Count('products'))
            .get(id=category.id)
        )
        return Response(CategorySerializer(category_with_count).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])  # [ДЗ-3: добавлены 'PUT', 'PATCH', 'DELETE']
def category_detail_api_view(request, id):
    category = get_object_or_404(Category, id=id)

    if request.method == 'GET':  # [ДЗ-3: обёрнут блок GET]
        category_with_count = (
            Category.objects.annotate(products_count=Count('products'))
            .get(id=category.id)
        )
        serializer = CategorySerializer(category_with_count)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # [ДЗ-3: добавлена обработка PUT и PATCH — изменение категории]
    if request.method in ['PUT', 'PATCH']:
        partial = request.method == 'PATCH'
        serializer = CategorySerializer(category, data=request.data, partial=partial)
        if serializer.is_valid():
            updated = serializer.save()
            category_with_count = (
                Category.objects.annotate(products_count=Count('products'))
                .get(id=updated.id)
            )
            return Response(CategorySerializer(category_with_count).data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    category.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)return Response(status=status.HTTP_204_NO_CONTENT)

# --- Товары ---
@api_view(['GET', 'POST'])
def product_list_api_view(request):
    if request.method == 'GET':
    	products = Product.objects.all()
    	serializer = ProductSerializer(products, many=True)
    	return Response(serializer.data, status=status.HTTP_200_OK)

    serializer = ProductSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def product_list_with_reviews_api_view(request):
    products = (
        Product.objects.prefetch_related('reviews')
        .annotate(avg_rating=Avg('reviews__stars'))
    )
    serializer = ProductWithReviewsSerializer(products, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def product_detail_api_view(request, id):
    product = get_object_or_404(Product, id=id)

    if request.method == 'GET':
    	serializer = ProductSerializer(product)
    	return Response(serializer.data, status=status.HTTP_200_OK)

    if request.method in ['PUT', 'PATCH']:
        partial = request.method == 'PATCH'
        serializer = ProductSerializer(product, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    product.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)

# --- Отзывы ---
@api_view(['GET', 'POST'])
def review_list_api_view(request):
    if request.method == 'GET':
    	reviews = Review.objects.all()
    	serializer = ReviewSerializer(reviews, many=True)
    	return Response(serializer.data, status=status.HTTP_200_OK)

    serializer = ReviewSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def review_detail_api_view(request, id):
    review = get_object_or_404(Review, id=id)
    if request.method == 'GET':
    	serializer = ReviewSerializer(review)
    	return Response(serializer.data, status=status.HTTP_200_OK)

    if request.method in ['PUT', 'PATCH']:
        partial = request.method == 'PATCH'
        serializer = ReviewSerializer(review, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    review.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
