from django.db.models import Avg
from rest_framework import serializers
from .models import Category, Product, Review


class CategorySerializer(serializers.ModelSerializer):
    products_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'name', 'products_count']

    def validate_name(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Название категории не может быть пустым.")
        if len(cleaned) < 2:
            raise serializers.ValidationError("Название категории должно содержать минимум 2 символа.")
        if any(char.isdigit() for char in cleaned):
            raise serializers.ValidationError("Название категории не должно состоять только из цифр или содержать цифры, если это не предусмотрено.")
        return cleaned


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'title', 'description', 'price', 'category']

    def validate_title(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Название товара не может быть пустым.")
        if len(cleaned) < 2:
            raise serializers.ValidationError("Название товара должно содержать минимум 2 символа.")
        return cleaned

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Цена товара должна быть больше 0.")
        return value

    def validate_description(self, value):
        if value is not None and not value.strip():
            raise serializers.ValidationError("Описание не может состоять только из пробелов.")
        return value.strip() if value is not None else value

    def validate(self, attrs):
        title = attrs.get('title', getattr(self.instance, 'title', None))
        description = attrs.get('description', getattr(self.instance, 'description', None))
        if title and description and title.strip().lower() == description.strip().lower():
            raise serializers.ValidationError({
                "description": "Описание товара не должно повторять его название."
            })
        return attrs


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['id', 'text', 'stars', 'product']

    def validate_text(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Текст отзыва не может быть пустым.")
        if len(cleaned) < 3:
            raise serializers.ValidationError("Текст отзыва должен содержать минимум 3 символа.")
        return cleaned

    def validate_stars(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Оценка (stars) должна быть от 1 до 5.")
        return value

    def validate(self, attrs):
        product = attrs.get('product', getattr(self.instance, 'product', None))
        stars = attrs.get('stars', getattr(self.instance, 'stars', None))
        if product is not None and stars is not None and stars == 1:
            text = attrs.get('text', getattr(self.instance, 'text', ''))
            if len(text.strip()) < 5:
                raise serializers.ValidationError({
                    "text": "Для оценки 1 укажите более подробный комментарий (минимум 5 символов)."
                })
        return attrs


class ProductWithReviewsSerializer(serializers.ModelSerializer):
    reviews = ReviewSerializer(many=True, read_only=True)
    rating = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ['id', 'title', 'description', 'price', 'category', 'reviews', 'rating']

    def get_rating(self, obj):
        if hasattr(obj, 'avg_rating'):
            return round(obj.avg_rating, 2) if obj.avg_rating is not None else None
        avg = obj.reviews.aggregate(avg_stars=Avg('stars'))['avg_stars']
        return round(avg, 2) if avg is not None else None