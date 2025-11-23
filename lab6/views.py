from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.http import HttpResponseForbidden, HttpResponse
from django.utils import timezone
from .forms import CustomAuthenticationForm, CustomUserCreationForm, UserProfileForm, PasswordChangeCustomForm
from .models import UserProfile, ProtectedResource, AccessLog
import json

# ==================== УТИЛИТЫ ====================

def log_access(request, resource_name, success=True):
    """Логирование доступа к ресурсам"""
    try:
        resource = ProtectedResource.objects.get(url_name=resource_name)
        AccessLog.objects.create(
            user=request.user if request.user.is_authenticated else None,
            resource=resource,
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            success=success
        )
    except ProtectedResource.DoesNotExist:
        pass

def get_client_ip(request):
    """Получение IP адреса клиента"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

def is_admin(user):
    """Проверка, является ли пользователь администратором"""
    return user.groups.filter(name='Администраторы').exists()

def is_teacher(user):
    """Проверка, является ли пользователь преподавателем"""
    return user.groups.filter(name='Преподаватели').exists()

def is_student(user):
    """Проверка, является ли пользователь студентом"""
    return user.groups.filter(name='Студенты').exists()

# ==================== ОСНОВНЫЕ ПРЕДСТАВЛЕНИЯ ====================

def lab6_home(request):
    """Главная страница лабораторной работы №6"""
    context = {
        'user': request.user,
        'is_authenticated': request.user.is_authenticated,
    }
    return render(request, 'lab6_home.html', context)

def login_view(request):
    """Представление для входа в систему"""
    if request.user.is_authenticated:
        return redirect('lab6:dashboard')
    
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Добро пожаловать, {user.username}!')
                
                # Логируем успешный вход
                log_access(request, 'login', success=True)
                
                next_url = request.GET.get('next', 'lab6:dashboard')
                return redirect(next_url)
            else:
                messages.error(request, 'Неверное имя пользователя или пароль')
                log_access(request, 'login', success=False)
        else:
            messages.error(request, 'Ошибка в форме входа')
            log_access(request, 'login', success=False)
    else:
        form = CustomAuthenticationForm()
    
    context = {'form': form}
    return render(request, 'login.html', context)

def register_view(request):
    """Представление для регистрации нового пользователя"""
    if request.user.is_authenticated:
        return redirect('lab6:dashboard')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Создаем профиль пользователя
            UserProfile.objects.create(user=user)
            
            # Добавляем в группу "Студенты" по умолчанию
            student_group, created = Group.objects.get_or_create(name='Студенты')
            user.groups.add(student_group)
            
            messages.success(request, 'Регистрация прошла успешно! Теперь вы можете войти в систему.')
            log_access(request, 'register', success=True)
            return redirect('lab6:login')
        else:
            messages.error(request, 'Исправьте ошибки в форме')
            log_access(request, 'register', success=False)
    else:
        form = CustomUserCreationForm()
    
    context = {'form': form}
    return render(request, 'register.html', context)

def logout_view(request):
    """Представление для выхода из системы"""
    if request.user.is_authenticated:
        log_access(request, 'logout', success=True)
        logout(request)
        messages.info(request, 'Вы успешно вышли из системы.')
    
    return redirect('lab6:lab6_home')

# ==================== ЗАЩИЩЕННЫЕ ПРЕДСТАВЛЕНИЯ ====================

@login_required
def dashboard(request):
    """Панель управления пользователя"""
    log_access(request, 'dashboard', success=True)
    
    # Статистика для дашборда
    user_logs = AccessLog.objects.filter(user=request.user).order_by('-access_time')[:10]
    
    context = {
        'user': request.user,
        'recent_logs': user_logs,
        'login_count': AccessLog.objects.filter(user=request.user, resource__url_name='login', success=True).count(),
    }
    return render(request, 'dashboard.html', context)

@login_required
def profile_view(request):
    """Просмотр и редактирование профиля"""
    log_access(request, 'profile', success=True)
    
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль успешно обновлен!')
            return redirect('lab6:profile')
    else:
        form = UserProfileForm(instance=profile)
    
    context = {
        'form': form,
        'profile': profile,
    }
    return render(request, 'profile.html', context)

@login_required
def change_password_view(request):
    """Смена пароля"""
    log_access(request, 'change_password', success=True)
    
    if request.method == 'POST':
        form = PasswordChangeCustomForm(request.POST)
        if form.is_valid():
            old_password = form.cleaned_data['old_password']
            new_password1 = form.cleaned_data['new_password1']
            new_password2 = form.cleaned_data['new_password2']
            
            # Проверяем старый пароль
            if not request.user.check_password(old_password):
                messages.error(request, 'Старый пароль неверен')
            elif new_password1 != new_password2:
                messages.error(request, 'Новые пароли не совпадают')
            else:
                request.user.set_password(new_password1)
                request.user.save()
                update_session_auth_hash(request, request.user)  # Поддерживаем сессию
                messages.success(request, 'Пароль успешно изменен!')
                return redirect('lab6:profile')
    else:
        form = PasswordChangeCustomForm()
    
    context = {'form': form}
    return render(request, 'change_password.html', context)

# ==================== РОЛЕВАЯ МОДЕЛЬ ДОСТУПА ====================

@login_required
@user_passes_test(is_student, login_url='lab6:access_denied')
def student_dashboard(request):
    """Дашборд для студентов"""
    log_access(request, 'student_dashboard', success=True)
    
    context = {
        'title': 'Панель студента',
        'message': 'Это защищенная зона для студентов. Здесь вы можете просматривать свои курсы и оценки.'
    }
    return render(request, 'protected_resource.html', context)

@login_required
@user_passes_test(is_teacher, login_url='lab6:access_denied')
def teacher_dashboard(request):
    """Дашборд для преподавателей"""
    log_access(request, 'teacher_dashboard', success=True)
    
    context = {
        'title': 'Панель преподавателя',
        'message': 'Это защищенная зона для преподавателей. Здесь вы можете управлять курсами и оценками студентов.'
    }
    return render(request, 'protected_resource.html', context)

@login_required
@user_passes_test(is_admin, login_url='lab6:access_denied')
def admin_dashboard(request):
    """Дашборд для администраторов"""
    log_access(request, 'admin_dashboard', success=True)
    
    # Статистика для админа
    total_users = User.objects.count()
    total_logs = AccessLog.objects.count()
    recent_logs = AccessLog.objects.select_related('user', 'resource').order_by('-access_time')[:20]
    
    context = {
        'title': 'Панель администратора',
        'message': 'Это защищенная зона для администраторов.',
        'total_users': total_users,
        'total_logs': total_logs,
        'recent_logs': recent_logs,
    }
    return render(request, 'admin_dashboard.html', context)

@login_required
def access_logs_view(request):
    """Просмотр логов доступа (только для админов и преподавателей)"""
    if not (is_admin(request.user) or is_teacher(request.user)):
        return redirect('lab6:access_denied')
    
    log_access(request, 'access_logs', success=True)
    
    logs = AccessLog.objects.select_related('user', 'resource').order_by('-access_time')[:50]
    
    context = {
        'logs': logs,
    }
    return render(request, 'access_logs.html', context)

# ==================== ОБРАБОТЧИКИ ОШИБОК ====================

def access_denied_view(request):
    """Страница "Доступ запрещен" """
    return render(request, 'errors/access_denied.html', status=403)

def custom_404(request, exception=None):
    """Кастомная страница 404"""
    return render(request, 'errors/404.html', status=404)

def custom_500(request):
    """Кастомная страница 500"""
    return render(request, 'errors/500.html', status=500)

# ==================== API ДЛЯ ТЕСТИРОВАНИЯ ====================

@login_required
def api_user_info(request):
    """API для получения информации о пользователе"""
    user_info = {
        'username': request.user.username,
        'email': request.user.email,
        'first_name': request.user.first_name,
        'last_name': request.user.last_name,
        'groups': list(request.user.groups.values_list('name', flat=True)),
        'is_authenticated': request.user.is_authenticated,
        'is_staff': request.user.is_staff,
        'is_superuser': request.user.is_superuser,
    }
    
    return HttpResponse(json.dumps(user_info, ensure_ascii=False), content_type='application/json')