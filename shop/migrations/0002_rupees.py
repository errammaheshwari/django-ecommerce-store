from decimal import Decimal
from django.db import migrations, models

RATE = Decimal("85")

def convert_products(apps, schema_editor):
    Product = apps.get_model("shop", "Product")
    for product in Product.objects.all():
        product.price = (product.price * RATE).quantize(Decimal("0.01"))
        if product.slug == "arc-table-light":
            product.art = "lamp-alt"
        elif product.slug == "sunday-mini-speaker":
            product.art = "speaker-alt"
        product.save(update_fields=["price", "art"])

def reverse_products(apps, schema_editor):
    Product = apps.get_model("shop", "Product")
    for product in Product.objects.all():
        product.price = (product.price / RATE).quantize(Decimal("0.01"))
        product.save(update_fields=["price"])

class Migration(migrations.Migration):
    dependencies = [("shop", "0001_initial")]
    operations = [
        migrations.AddField(model_name="order", name="currency",
            field=models.CharField(max_length=3, default="USD", choices=[("INR", "INR"), ("USD", "USD")])),
        migrations.AlterField(model_name="order", name="currency",
            field=models.CharField(max_length=3, default="INR", choices=[("INR", "INR"), ("USD", "USD")])),
        migrations.RunPython(convert_products, reverse_products),
    ]
