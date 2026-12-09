from rest_framework import serializers
from django.utils.text import slugify
from .models import Tag, Recipe
from authors.validators import AuthorsRecipeValidator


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
    cover = serializers.ImageField(required=False)
    tags_objects = TagSerializer(source='tags', many=True, read_only=True)
    tag_links = serializers.HyperlinkedRelatedField(
        source='tags', view_name='recipes:tag_api_v2_tag', many=True, read_only=True)


    def get_preparation(self, Recipe):
        return f"{Recipe.preparation_time} {Recipe.preparation_time_unit}"


    def validate_title(self, value):
        title = value
        if len(title) < 5:
            raise serializers.ValidationError(
                'O título deve ter pelo menos 5 caracteres.'
            )

        slug = slugify(value)
        if Recipe.objects.filter(slug=slug).exists():
            raise serializers.ValidationError(
                'Já existe uma receita com esse slug.'
            )
        return title
    
    
    def validate(self, attrs):
        if self.instance is not None and attrs.get('servings') is None:
            attrs['servings'] = self.instance.servings
            
        if self.instance is not None and attrs.get('preparation_time') is None:
                    attrs['preparation_time'] = self.instance.preparation_time
        
        super_validate = super().validate(attrs)
        AuthorsRecipeValidator(
            data=attrs,
            ErrorClass=serializers.ValidationError,
        )
        return super_validate
    
    
    def save(self, **kwargs):
        return super().save(**kwargs)
    
    
    def create(self, validated_data):
        return super().create(validated_data)
    
    
    def update(self, instance, validated_data):
        return super().update(instance, validated_data)