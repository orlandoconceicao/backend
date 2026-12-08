from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.views import TokenVerifyView
from rest_framework.routers import SimpleRouter
from django.urls import path, include
from recipes import views
    
# recipes:recipe
app_name = 'recipes'

recipe_api_v2_router = SimpleRouter()
recipe_api_v2_router.register('recipe/api/v2' , views.RecipeAPIv2ViewSet, basename='recipes_api')

urlpatterns = [
    path('', views.RecipeListViewHome.as_view(), name='home'),
    
    path('recipes/search/', views.RecipeListViewSearch.as_view(), name='search'),
    path('recipes/category/<int:category_id>/', views.RecipeListViewCategory.as_view(), name='category'),
    path('recipes/<int:id>/', views.RecipeDetail.as_view(), name='recipe'),
    
    path("recipes/api/v1/", views.RecipeListViewHomeAPI.as_view(), name="recipe_api_v1"),
    path("recipes/api/v1/<int:pk>/", views.RecipeDetailAPI.as_view(), name="recipe_api_v1_detail"),
    
    path("recipes/tags/<slug:slug>/", views.RecipeListViewTag.as_view(), name="tag"),
    path("recipes/api/v2/tag/<int:pk>/", views.tag_api_detail, name="tag_api_v2_tag"),
    
    path('recipes/api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('recipes/api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('recipes/api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    
    path('', include(recipe_api_v2_router.urls)),
]
