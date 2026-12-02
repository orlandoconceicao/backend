from rest_framework import serializers


class RecipeSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField(max_length=65)
    description = serializers.CharField(max_length=165)
    # troca o nome no serializer, mas usando o campo do model
    public = serializers.BooleanField(source='is_published')
    # mesmo coisa do anterior mas pega masi de um campo do model
    preparation = serializers.SerializerMethodField()
    # get_ antes do nome de cima
    def get_preparation(self, Recipe):
        return f"{Recipe.preparation_time} {Recipe.preparation_time_unit}"