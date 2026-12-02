from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Category, Tag


class TagSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField(max_length=255)
    slug = serializers.SlugField()

class RecipeSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField(max_length=65)
    description = serializers.CharField(max_length=165)
    public = serializers.BooleanField(source='is_published')
    preparation = serializers.SerializerMethodField()
    category_name = serializers.StringRelatedField(source='category')
    id_category = serializers.PrimaryKeyRelatedField(source='category', queryset=Category.objects.all())
    author_name = serializers.StringRelatedField(source='author')
    id_author = serializers.PrimaryKeyRelatedField(source='author', queryset=User.objects.all())
    tags = serializers.PrimaryKeyRelatedField(queryset=Tag.objects.all(), many=True)
    tags_objects = TagSerializer(source='tags', many=True)
    tag_links = serializers.HyperlinkedRelatedField(
        source='tags', queryset=Tag.objects.all(), view_name='recipes:tag_api_v2_tag', many=True)

    def get_preparation(self, Recipe):
        return f"{Recipe.preparation_time} {Recipe.preparation_time_unit}"