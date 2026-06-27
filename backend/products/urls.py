from django.urls import path
from .views import ProductSearchView, ProductDetailView, ProductCategoryView, ProductCreateView

urlpatterns = [
    path('search', ProductSearchView.as_view(), name='product_search'),
    path('<int:pk>', ProductDetailView.as_view(), name='product_detail'),
    path('category/<str:category>', ProductCategoryView.as_view(), name='product_category'),
    path('', ProductCreateView.as_view(), name='product_create'),
]
