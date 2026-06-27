import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rivyou_search.settings')
django.setup()
from products.models import Product
from django.db.models import Q
Product.objects.all().delete()
Product.objects.create(
    id=4,
    product_name="Clear Case",
    product_description="Protects your smartphone",
    category="Back Covers",
    tags=["case", "clear"]
)
query = 'smartphone'
qs = Product.objects.filter(
    Q(category__iexact=query) |
    Q(tags__icontains=query) |
    Q(product_name__icontains=query) |
    Q(product_description__icontains=query)
)
print("Count:", qs.count())
