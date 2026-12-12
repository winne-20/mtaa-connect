from django.db import migrations

DEFAULT_CATEGORIES = [
    ('Food Delivery', 'Meals and groceries delivered to your door'),
    ('Gas Delivery', 'Cooking gas cylinder refills and delivery'),
    ('Laundry', 'Washing, ironing and dry cleaning'),
    ('Cleaning', 'House and office cleaning'),
    ('Water Delivery', 'Drinking water delivery'),
    ('Errands', 'Shopping, pick-ups and other errands'),
]


def add_categories(apps, schema_editor):
    Category = apps.get_model('services', 'Category')
    for name, description in DEFAULT_CATEGORIES:
        Category.objects.get_or_create(name=name, defaults={'description': description})


def remove_categories(apps, schema_editor):
    Category = apps.get_model('services', 'Category')
    Category.objects.filter(name__in=[n for n, _ in DEFAULT_CATEGORIES]).delete()


class Migration(migrations.Migration):
    dependencies = [('services', '0001_initial')]
    operations = [migrations.RunPython(add_categories, remove_categories)]
