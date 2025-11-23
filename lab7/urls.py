from django.urls import path
from . import views

app_name = 'lab7'

urlpatterns = [
    # Главная страница
    path('', views.lab7_home, name='lab7_home'),
    
    # Демонстрации технологий
    path('demo-cookies/', views.demo_cookies, name='demo_cookies'),
    path('demo-sessions/', views.demo_sessions, name='demo_sessions'),
    path('shopping-cart/', views.shopping_cart_view, name='shopping_cart'),
    path('message-board/', views.message_board_view, name='message_board'),
    
    # Пользовательские настройки и статистика
    path('preferences/', views.user_preferences_view, name='user_preferences'),
    path('statistics/', views.user_statistics_view, name='user_statistics'),
    
    # API endpoints
    path('api/session-info/', views.api_session_info, name='api_session_info'),
    path('api/save-preferences/', views.api_save_preferences, name='api_save_preferences'),
    path('clear-session/', views.clear_session_data, name='clear_session'),
]