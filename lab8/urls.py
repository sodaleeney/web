from django.urls import path
from . import views

app_name = 'lab8'

urlpatterns = [
    # Главная страница
    path('', views.lab8_home, name='lab8_home'),
    
    # Страницы приложения
    path('catalog/', views.book_catalog, name='book_catalog'),
    path('book/<int:book_id>/', views.book_detail, name='book_detail'),
    path('dashboard/', views.reader_dashboard, name='reader_dashboard'),
    
    # Демонстрационные страницы
    path('api-demo/', views.api_demo, name='api_demo'),
    path('modern-ui/', views.modern_ui_demo, name='modern_ui_demo'),
    
    # API endpoints
    path('api/books/', views.api_books, name='api_books'),
    path('api/books/<int:book_id>/', views.api_book_detail, name='api_book_detail'),
    path('api/reviews/', views.api_reviews, name='api_reviews'),
    path('api/reviews/<int:book_id>/', views.api_reviews, name='api_book_reviews'),
    path('api/statistics/', views.api_statistics, name='api_statistics'),
]