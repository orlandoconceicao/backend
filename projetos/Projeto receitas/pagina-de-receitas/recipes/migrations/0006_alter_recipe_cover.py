from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('recipes', '0005_alter_recipe_tags'),
    ]

    operations = [
        migrations.AlterField(
            model_name='recipe',
            name='cover',
            field=models.ImageField(
                blank=True,
                upload_to='recipes/covers/%Y/%m/%d/',
            ),
        ),
    ]
