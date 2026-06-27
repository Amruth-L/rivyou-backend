from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q
from .models import Product
from .serializers import ProductSerializer
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse
from drf_spectacular.types import OpenApiTypes

class ProductSearchView(APIView):
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        parameters=[
            OpenApiParameter(name='q', description='Search query', required=True, type=OpenApiTypes.STR),
        ],
        responses={200: OpenApiResponse(description="Search Results")}
    )
    def get(self, request, *args, **kwargs):
        query = request.query_params.get('q', '')
        limit_str = request.query_params.get('limit', '20')
        category_filter = request.query_params.get('category_filter', None)

        try:
            limit = int(limit_str)
        except ValueError:
            limit = 20

        if not query:
            return Response({"query": query, "total_results": 0, "results": []})

        qs = Product.objects.all()
        if category_filter:
            qs = qs.filter(category__iexact=category_filter)

        q_lower = query.lower()
        
        # Coarse filter to reduce in-memory processing
        qs = qs.filter(
            Q(category__icontains=query) |
            Q(tags__icontains=query) |
            Q(product_name__icontains=query) |
            Q(product_description__icontains=query)
        )

        results = []
        for p in qs:
            score = 0.0
            reason = ""
            
            is_tier1 = q_lower in p.category.lower()
            
            tag_exact = False
            tag_partial = False
            matching_tags = 0
            for tag in p.tags:
                tag_l = tag.lower()
                if tag_l == q_lower:
                    tag_exact = True
                    matching_tags += 1
                elif q_lower in tag_l:
                    tag_partial = True
                    matching_tags += 1
                    
            is_tier3 = q_lower in p.product_name.lower() or q_lower in p.product_description.lower()

            if is_tier1:
                score = 0.9 + (0.01 * matching_tags)
                reason = "Category match"
            elif tag_exact or tag_partial:
                score = 0.7 if tag_exact else 0.5
                score += (0.01 * matching_tags)
                reason = f"Tag match ({query})"
            elif is_tier3:
                score = 0.3
                reason = "Description/Name match"
            else:
                continue
                
            p.relevance_score = min(score, 1.0)
            p.rank_reason = reason
            results.append(p)
            
        results.sort(key=lambda x: x.relevance_score, reverse=True)
        
        total = len(results)
        results = results[:limit]
        
        serializer = ProductSerializer(results, many=True)
        return Response({
            "query": query,
            "total_results": total,
            "results": serializer.data
        })

class ProductDetailView(generics.RetrieveAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = (IsAuthenticated,)

class ProductCategoryView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        category = self.kwargs['category']
        return Product.objects.filter(category__iexact=category)

class ProductCreateView(generics.CreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = (IsAuthenticated, IsAdminUser)
