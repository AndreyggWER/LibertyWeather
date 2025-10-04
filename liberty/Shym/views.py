from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.cache import cache_page
from .nasa_api import NASAPowerAPI
from geopy.geocoders import Nominatim
import json
from datetime import datetime
from rest_framework import status, permissions, generics, filters
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.parsers import MultiPartParser, JSONParser
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.db.models import Q
from .models import Post, Comment, Like, UserProfile
from .serializers import (
    UserSerializer, UserProfileSerializer, PostSerializer, 
    CommentSerializer, LikeSerializer, UserRegistrationSerializer,
    PostCreateUpdateSerializer
)

# Weather-related views
@cache_page(60 * 30)
def index(request):
    """Главная страница с текущей погодой"""
    city = request.GET.get('city', 'Шымкент')

    # Получаем координаты города
    coords = get_city_coordinates(city)

    if coords:
        weather_data = NASAPowerAPI.get_current_weather(coords['latitude'], coords['longitude'])
    else:
        weather_data = None

    context = {
        'current_weather': weather_data,
        'city': city,
        'coords': coords
    }
    return render(request, 'Shym/HTML/Weather application.html', context)


@cache_page(60 * 30)
def uv_index(request):
    """Страница с УФ-индексом"""
    city = request.GET.get('city', 'Шымкент')
    coords = get_city_coordinates(city)

    if coords:
        uv_data = NASAPowerAPI.get_uv_forecast(7, coords['latitude'], coords['longitude'])
    else:
        uv_data = []

    context = {
        'uv_data': uv_data,
        'city': city,
        'coords': coords
    }
    return render(request, 'Shym/HTML/UV_Index.html', context)


def pollen(request):
    """Страница с информацией о пыльце"""
    city = request.GET.get('city', 'Шымкент')

    # Здесь можно добавить логику для данных о пыльце
    context = {
        'city': city,
        'pollen_data': {
            'level': 'низкий',
            'types': ['амброзия', 'полынь'],
            'risk': 'минимальный'
        }
    }
    return render(request, 'Shym/HTML/pollen.html', context)


@cache_page(60 * 60)  # Кэшируем на 1 час
def weather_month(request):
    """Прогноз погоды на месяц"""
    city = request.GET.get('city', 'Шымкент')
    coords = get_city_coordinates(city)

    now = timezone.now()

    if coords:
        monthly_data = NASAPowerAPI.get_monthly_forecast(
            now.year, now.month,
            coords['latitude'], coords['longitude']
        )
    else:
        monthly_data = []

    context = {
        'monthly_data': monthly_data,
        'city': city,
        'current_month': now.strftime('%B'),
        'coords': coords
    }
    return render(request, 'Shym/HTML/weather_month.html', context)


@cache_page(60 * 30)  # Кэшируем на 30 минут
def weather_10days(request):
    """Прогноз погоды на 10 дней"""
    city = request.GET.get('city', 'Шымкент')
    coords = get_city_coordinates(city)

    if coords:
        ten_day_data = NASAPowerAPI.get_10day_forecast(coords['latitude'], coords['longitude'])
    else:
        ten_day_data = []

    context = {
        'ten_day_data': ten_day_data,
        'city': city,
        'coords': coords
    }
    return render(request, 'Shym/HTML/the_weather_for_10days.html', context)


def nasa_api_proxy(request):
    """Прокси для NASA API (для фронтенда)"""
    start_date = request.GET.get('start', '20240101')
    end_date = request.GET.get('end', '20240102')
    lat = request.GET.get('lat')
    lon = request.GET.get('lon')
    city = request.GET.get('city', 'Шымкент')

    if lat and lon:
        data = NASAPowerAPI.get_weather_data(start_date, end_date, float(lat), float(lon))
    else:
        coords = get_city_coordinates(city)
        if coords:
            data = NASAPowerAPI.get_weather_data(
                start_date, end_date,
                coords['latitude'], coords['longitude']
            )
        else:
            data = None

    if data:
        return JsonResponse(data)
    else:
        return JsonResponse({'error': 'Failed to fetch data from NASA API'}, status=500)


def geocode_city(request):
    """Геокодирование города в координаты"""
    city_name = request.GET.get('city', 'Шымкент')

    try:
        coords = get_city_coordinates(city_name)

        if coords:
            return JsonResponse(coords)
        else:
            return JsonResponse({'error': 'Город не найден'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def get_city_coordinates(city_name):
    """Получение координат города"""
    try:
        geolocator = Nominatim(user_agent="weather_app")
        location = geolocator.geocode(city_name + ", Казахстан")

        if location:
            return {
                'latitude': location.latitude,
                'longitude': location.longitude,
                'address': location.address
            }
        return None
    except Exception as e:
        print(f"Ошибка геокодирования: {e}")
        return None


# API Views
class UserRegistrationView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({"message": "User registered successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserLoginView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        
        if user is not None:
            login(request, user)
            return Response({"message": "Login successful"}, status=status.HTTP_200_OK)
        return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

class UserLogoutView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        logout(request)
        return Response({"message": "Logout successful"}, status=status.HTTP_200_OK)

class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request, username=None):
        if username:
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)
        else:
            user = request.user
            
        profile = user.profile
        serializer = UserProfileSerializer(profile)
        return Response(serializer.data)
    
    def put(self, request):
        profile = request.user.profile
        serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class PostListCreateView(generics.ListCreateAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, JSONParser]
    filter_backends = [filters.OrderingFilter, filters.SearchFilter]
    ordering_fields = ['created_at', 'likes_count', 'comments_count']
    search_fields = ['title', 'content', 'author__username']
    
    def get_queryset(self):
        # Get posts from users that the current user follows
        following = self.request.user.following.values_list('id', flat=True)
        return Post.objects.filter(
            Q(author__in=following) | Q(author=self.request.user)
        ).order_by('-created_at')
    
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return PostCreateUpdateSerializer
        return PostSerializer
    
    def perform_update(self, serializer):
        if serializer.instance.author != self.request.user:
            return Response(
                {"error": "You don't have permission to edit this post"}, 
                status=status.HTTP_403_FORBIDDEN
            )
        serializer.save()
    
    def perform_destroy(self, instance):
        if instance.author != self.request.user:
            return Response(
                {"error": "You don't have permission to delete this post"}, 
                status=status.HTTP_403_FORBIDDEN
            )
        instance.delete()

class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        post_id = self.kwargs.get('post_id')
        return Comment.objects.filter(post_id=post_id).order_by('-created_at')
    
    def perform_create(self, serializer):
        post = get_object_or_404(Post, id=self.kwargs.get('post_id'))
        serializer.save(author=self.request.user, post=post)

class LikePostView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, post_id):
        post = get_object_or_404(Post, id=post_id)
        like, created = Like.objects.get_or_create(user=request.user, post=post)
        
        if not created:
            like.delete()
            return Response({"message": "Post unliked"}, status=status.HTTP_200_OK)
            
        return Response({"message": "Post liked"}, status=status.HTTP_201_CREATED)

class UserPostsView(generics.ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        username = self.kwargs.get('username')
        user = get_object_or_404(User, username=username)
        return Post.objects.filter(author=user).order_by('-created_at')

class FollowUserView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, username):
        try:
            user_to_follow = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)
        
        if user_to_follow == request.user:
            return Response({"error": "You cannot follow yourself"}, status=status.HTTP_400_BAD_REQUEST)
            
        if request.user.profile.following.filter(id=user_to_follow.id).exists():
            request.user.profile.following.remove(user_to_follow)
            return Response({"message": f"Unfollowed {username}"})
        else:
            request.user.profile.following.add(user_to_follow)
            return Response({"message": f"Following {username}"})

# Weather utility functions
def get_city_coordinates(city_name):
    """Получение координат города"""
    geolocator = Nominatim(user_agent="weather_app")
    try:
        location = geolocator.geocode(city_name)
        if location:
            return {
                'latitude': location.latitude,
                'longitude': location.longitude,
                'address': location.address
            }
    except Exception as e:
        print(f"Error getting coordinates for {city_name}: {str(e)}")
    return None

def get_nasa_data(request):
    """Get NASA APOD (Astronomy Picture of the Day) data"""
    try:
        import requests
        response = requests.get('https://api.nasa.gov/planetary/apod?api_key=DEMO_KEY')
        if response.status_code == 200:
            return JsonResponse(response.json())
        return JsonResponse({'error': 'Failed to fetch NASA data'}, status=500)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

def get_nasa_weather(request):
    """Get NASA weather data for a specific location"""
    try:
        city = request.GET.get('city', 'Шымкент')
        coords = get_city_coordinates(city)
        
        if coords:
            weather_data = NASAPowerAPI.get_current_weather(coords['latitude'], coords['longitude'])
            return JsonResponse({
                'location': city,
                'coordinates': coords,
                'weather': weather_data
            })
        return JsonResponse({'error': 'Could not get coordinates'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)