from django.urls import path
from . import views

app_name = 'lab6'

urlpatterns = [
    # Главная страница
    path('', views.lab6_home, name='lab6_home'),
    
    # Аутентификация
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # Защищенные страницы (общие)
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile_view, name='profile'),
    path('change-password/', views.change_password_view, name='change_password'),
    
    # Ролевой доступ
    path('student/', views.student_dashboard, name='student_dashboard'),
    path('teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    
    # Логи и мониторинг
    path('access-logs/', views.access_logs_view, name='access_logs'),
    path('api/user-info/', views.api_user_info, name='api_user_info'),
    
    # Обработчики ошибок
    path('access-denied/', views.access_denied_view, name='access_denied'),
]