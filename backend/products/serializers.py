from rest_framework import serializers
from .models import Product

class ProductSerializer(serializers.ModelSerializer):
    relevance_score = serializers.FloatField(read_only=True, required=False)
    rank_reason = serializers.CharField(read_only=True, required=False)

    class Meta:
        model = Product
        fields = ('id', 'product_name', 'product_description', 'category', 'tags', 'relevance_score', 'rank_reason')
