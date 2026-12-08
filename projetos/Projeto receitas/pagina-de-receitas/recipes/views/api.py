from rest_framework.pagination import PageNumberPagination
from ..serializers import RecipeSerializer, TagSerializer
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import api_view
from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from tags.models import Tag
from ..models import Recipe


class RecipeAPIv2Pagination(PageNumberPagination):
    page_size = 1


class RecipeAPIv2ViewSet(ModelViewSet):
    queryset = Recipe.objects.get_published()
    serializer_class = RecipeSerializer
    pagination_class = RecipeAPIv2Pagination

    def get_queryset(self):
        qs = super().get_queryset()
        category_id = self.request.queryset_params.get("category_id", "")

        if category_id != "" and category_id.isnumeric():
            qs = qs.filter(category_id=category_id)

        return qs


@api_view()
def tag_api_detail(request, pk):
    tag = get_object_or_404(Tag.objects.all(), pk=pk)
    serializer = TagSerializer(instance=tag, context={"request": request}, many=False)
    return Response(serializer.data)
