# Liberty - Social Media Backend API

A robust and scalable Django REST Framework backend for a social media application with weather integration.

## Features

- User authentication with JWT
- User profiles with follow/unfollow functionality
- Create, read, update, and delete posts
- Like/unlike posts
- Comment on posts
- Weather information integration
- RESTful API endpoints
- File uploads (profile pictures, post images)
- Pagination, filtering, and search

## Tech Stack

- **Backend:** Django 4.2
- **Database:** SQLite (can be easily configured for PostgreSQL/MySQL)
- **Authentication:** JWT (JSON Web Tokens)
- **API Documentation:** Swagger/OpenAPI (coming soon)
- **Image Processing:** Pillow

## Getting Started

### Prerequisites

- Python 3.8+
- pip (Python package manager)
- Virtual environment (recommended)

### Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd liberty
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run migrations:
   ```bash
   python manage.py migrate
   ```

5. Create a superuser (admin):
   ```bash
   python manage.py createsuperuser
   ```

6. Run the development server:
   ```bash
   python manage.py runserver
   ```

## API Endpoints

### Authentication

- `POST /api/v1/auth/register/` - Register a new user
- `POST /api/v1/auth/login/` - Login and get JWT tokens
- `POST /api/v1/auth/logout/` - Logout
- `POST /api/v1/auth/token/` - Get JWT token (for API clients)
- `POST /api/v1/auth/token/refresh/` - Refresh JWT token

### Users

- `GET /api/v1/users/me/` - Get current user's profile
- `GET /api/v1/users/<username>/` - Get user profile by username
- `PUT /api/v1/users/me/` - Update current user's profile
- `POST /api/v1/users/<username>/follow/` - Follow/unfollow a user
- `GET /api/v1/users/<username>/posts/` - Get posts by a specific user

### Posts

- `GET /api/v1/posts/` - List all posts (from followed users)
- `POST /api/v1/posts/` - Create a new post
- `GET /api/v1/posts/<pk>/` - Get a specific post
- `PUT /api/v1/posts/<pk>/` - Update a post
- `DELETE /api/v1/posts/<pk>/` - Delete a post
- `POST /api/v1/posts/<post_id>/like/` - Like/unlike a post
- `GET /api/v1/posts/<post_id>/comments/` - Get comments for a post
- `POST /api/v1/posts/<post_id>/comments/` - Add a comment to a post

### Weather

- `GET /` - Weather dashboard
- `GET /uv-index/` - UV index information
- `GET /pollen/` - Pollen information
- `GET /month/` - Monthly weather forecast
- `GET /10days/` - 10-day weather forecast
- `GET /api/v1/nasa/` - NASA weather data API proxy
- `GET /api/v1/geocode/` - Geocoding service

## Environment Variables

Create a `.env` file in the project root with the following variables:

```
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1
```

## Project Structure

```
liberty/
├── Shym/                   # Main app
│   ├── migrations/         # Database migrations
│   ├── templates/          # HTML templates
│   ├── __init__.py
│   ├── admin.py           # Admin site configuration
│   ├── apps.py            # App config
│   ├── models.py          # Database models
│   ├── permissions.py     # Custom permissions
│   ├── serializers.py     # API serializers
│   ├── urls.py           # URL routing
│   └── views.py          # View functions and classes
├── liberty/               # Project settings
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py       # Project settings
│   ├── urls.py          # Main URL configuration
│   └── wsgi.py
├── media/                # User-uploaded files
├── static/               # Static files
├── manage.py            # Django management script
└── requirements.txt     # Project dependencies
```

## Contributing

1. Fork the repository
2. Create a new branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -am 'Add some feature'`
4. Push to the branch: `git push origin feature/your-feature`
5. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Django REST Framework
- SimpleJWT
- NASA Power API
- Geopy
