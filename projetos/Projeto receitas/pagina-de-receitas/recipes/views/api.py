from ..serializers import RecipeSerializer, TagSerializer
from rest_framework.decorators import api_view
from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework import status
from tags.models import Tag
from ..models import Recipe


@api_view(http_method_names=["get", "post"])
def recipe_api_list(request):
    if request.method == "GET":
        recipes = Recipe.objects.get_published()[:10]
        serializer = RecipeSerializer(
            instance=recipes,
            context={"request": request},
            many=True,
        )
        return Response(serializer.data)
    elif request.method == "POST":
        serializer = RecipeSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view()
def recipe_api_detail(request, pk):
    recipe = Recipe.objects.get_published().filter(pk=pk).first()

    if recipe:
        serializer = RecipeSerializer(
            instance=recipe,
            context={"request": request},
        )
        return Response(serializer.data)
    else:
        return Response({"detail": "Não encontrado."}, status=status.HTTP_404_NOT_FOUND)


@api_view()
def tag_api_detail(request, pk):
    tag = get_object_or_404(Tag.objects.all(), pk=pk)
    serializer = TagSerializer(instance=tag, context={"request": request}, many=False)
    return Response(serializer.data)
