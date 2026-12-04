from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Category, Tag, Recipe


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug']
    #id = serializers.IntegerField()
    #name = serializers.CharField(max_length=255)
    #slug = serializers.SlugField()

class RecipeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recipe
        fields = [
            'author', 'id', 'title', 'description', 'category',
            'preparation_time', 'preparation_time_unit',
            'servings', 'servings_unit', 'preparation_steps',
            'preparation_steps_is_html', 'cover', 'preparation',
            'public', 'tags_objects', 'tags', 'tag_links',
        ]
        
    
    # Ter abaixo APENAS campos personalizados /// read_only=True, apenas para leitura, não para escrita
    public = serializers.BooleanField(source='is_published', read_only=True)
    preparation = serializers.SerializerMethodField(read_only=True)
    category = serializers.StringRelatedField(read_only=True)
    tags_objects = TagSerializer(source='tags', many=True, read_only=True)
    tag_links = serializers.HyperlinkedRelatedField(
        source='tags', view_name='recipes:tag_api_v2_tag', many=True, read_only=True)

    def get_preparation(self, Recipe):
        return f"{Recipe.preparation_time} {Recipe.preparation_time_unit}"