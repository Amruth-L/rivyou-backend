from django.db import models

class Product(models.Model):
    id = models.IntegerField(primary_key=True)
    product_name = models.CharField(max_length=255)
    product_description = models.TextField()
    category = models.CharField(max_length=100, db_index=True)
    tags = models.JSONField(default=list)

    def __str__(self):
        return self.product_name
