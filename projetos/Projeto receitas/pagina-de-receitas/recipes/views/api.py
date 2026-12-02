from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..serializers import RecipeSerializer
from django.shortcuts import get_object_or_404
from rest_framework import status
from ..models import Recipe


@api_view()
def recipe_api_list(request):
    recipes = Recipe.objects.get_published()
    serializer = RecipeSerializer(instance=recipes, many=True)
    return Response(serializer.data)


@api_view()
def recipe_api_detail(request, pk):
    # codigo usado no curso 3 debaixo
    # recipe = get_object_or_404(Recipe.objects.get_published(), pk=pk)
    # serializer = RecipeSerializer(instance=recipe, many=False)
    # return Response(serializer.data)
    
    # forma de trocar mensagem de erro padrao do django rest framework,
    # e trocar o status code para qualquer valor, no caso 418 - I'm a teapot"
    recipe = Recipe.objects.get_published().filter(pk=pk).first()
    
    if recipe:
        serializer = RecipeSerializer(instance=recipe, many=False)
        return Response(serializer.data)
    else:
        return Response({
            "detail": "Nenhuma receita encontrada com esse ID."
            }, status=status.HTTP_418_IM_A_TEAPOT)