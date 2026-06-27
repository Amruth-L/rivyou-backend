import csv
from django.core.management.base import BaseCommand
from products.models import Product

class Command(BaseCommand):
    help = 'Load products from CSV file'

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help='Path to the CSV file')

    def handle(self, *args, **kwargs):
        csv_file = kwargs['csv_file']
        
        products_to_create = []
        with open(csv_file, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                tags_str = row.get('tags', '')
                tags_list = [tag.strip() for tag in tags_str.split(',') if tag.strip()]
                
                products_to_create.append(
                    Product(
                        id=int(row['id']),
                        product_name=row['product_name'],
                        product_description=row['product_description'],
                        category=row['category'],
                        tags=tags_list
                    )
                )
                
        Product.objects.bulk_create(products_to_create, ignore_conflicts=True)
        self.stdout.write(self.style.SUCCESS(f'Successfully loaded {len(products_to_create)} products.'))
