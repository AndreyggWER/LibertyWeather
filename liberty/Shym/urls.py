from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from . import views

app_name = 'Shym'

# Create a router for API views
router = DefaultRouter()

# Weather-related URLs
weather_patterns = [
    path('', views.index, name='index'),
    path('uv-index/', views.uv_index, name='uv_index'),
    path('pollen/', views.pollen, name='pollen'),
    path('month/', views.weather_month, name='weather_month'),
    path('10days/', views.weather_10days, name='weather_10days'),
    path('api/nasa-data/', views.get_nasa_data, name='get_nasa_data'),
    path('api/nasa-weather/', views.get_nasa_weather, name='get_nasa_weather'),
]

# API v1 URLs
api_v1_patterns = [
    # Authentication
    path('auth/register/', views.UserRegistrationView.as_view(), name='register'),
    path('auth/login/', views.UserLoginView.as_view(), name='login'),
    path('auth/logout/', views.UserLogoutView.as_view(), name='logout'),
    path('auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # User profiles
    path('users/me/', views.UserProfileView.as_view(), name='my_profile'),
    path('users/<str:username>/', views.UserProfileView.as_view(), name='user_profile'),
    path('users/<str:username>/follow/', views.FollowUserView.as_view(), name='follow_user'),
    path('users/<str:username>/posts/', views.UserPostsView.as_view(), name='user_posts'),
    
    # Posts
    path('posts/', views.PostListCreateView.as_view(), name='post_list'),
    path('posts/<int:pk>/', views.PostDetailView.as_view(), name='post_detail'),
    path('posts/<int:post_id>/comments/', views.CommentListCreateView.as_view(), name='comment_list'),
    path('posts/<int:post_id>/like/', views.LikePostView.as_view(), name='like_post'),
    
    # Weather API
    path('nasa/', views.nasa_api_proxy, name='nasa_api'),
    path('geocode/', views.geocode_city, name='geocode'),
]

urlpatterns = [
    # Frontend views
    path('', include(weather_patterns)),
    
    # API v1
    path('api/v1/', include(api_v1_patterns)),
]