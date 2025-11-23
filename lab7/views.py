from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
import json
from .models import UserPreferences, ShoppingCart, CartItem, UserVisit, Message
from .forms import UserPreferencesForm, AddToCartForm, MessageForm, CookiePreferencesForm, SessionDataForm

# ==================== УТИЛИТЫ ====================

def get_client_ip(request):
    """Получение IP адреса клиента"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

def log_visit(request, page_url):
    """Логирование посещения страницы"""
    if request.user.is_authenticated:
        UserVisit.objects.create(
            user=request.user,
            session_key=request.session.session_key,
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            page_url=page_url
        )

def get_or_create_cart(request):
    """Получение или создание корзины для сессии/пользователя"""
    cart = None
    
    if request.user.is_authenticated:
        # Для авторизованных пользователей - ищем по пользователю
        cart, created = ShoppingCart.objects.get_or_create(user=request.user)
    else:
        # Для анонимных пользователей - ищем по сессии
        if not request.session.session_key:
            request.session.create()
        
        cart, created = ShoppingCart.objects.get_or_create(
            session_key=request.session.session_key,
            user__isnull=True
        )
    
    return cart

def get_user_preferences(request):
    """Получение настроек пользователя из сессии/cookies/БД"""
    preferences = {}
    
    # Пробуем получить из сессии
    if 'user_preferences' in request.session:
        preferences = request.session['user_preferences']
    
    # Пробуем получить из cookies
    elif 'user_preferences' in request.COOKIES:
        try:
            preferences = json.loads(request.COOKIES['user_preferences'])
        except:
            pass
    
    # Для авторизованных пользователей - из БД
    elif request.user.is_authenticated:
        user_prefs, created = UserPreferences.objects.get_or_create(user=request.user)
        preferences = {
            'theme': user_prefs.theme,
            'language': user_prefs.language,
            'notifications_enabled': user_prefs.notifications_enabled,
            'items_per_page': user_prefs.items_per_page,
        }
        # Сохраняем в сессию для быстрого доступа
        request.session['user_preferences'] = preferences
    
    # Значения по умолчанию
    default_preferences = {
        'theme': 'light',
        'language': 'ru',
        'notifications_enabled': True,
        'items_per_page': 10,
    }
    
    # Объединяем с настройками по умолчанию
    for key, value in default_preferences.items():
        if key not in preferences:
            preferences[key] = value
    
    return preferences

# ==================== ОСНОВНЫЕ ПРЕДСТАВЛЕНИЯ ====================

def lab7_home(request):
    """Главная страница лабораторной работы №7"""
    log_visit(request, '/lab7/')
    
    # Получаем настройки пользователя
    preferences = get_user_preferences(request)
    
    # Статистика для главной страницы
    stats = {
        'session_visits': UserVisit.objects.filter(session_key=request.session.session_key).count(),
        'total_visits': UserVisit.objects.count(),
        'active_carts': ShoppingCart.objects.count(),
        'unread_messages': Message.objects.filter(session_key=request.session.session_key, is_read=False).count(),
    }
    
    context = {
        'preferences': preferences,
        'stats': stats,
        'session_id': request.session.session_key,
        'session_data': dict(request.session),
    }
    return render(request, 'lab7_home.html', context)

def demo_cookies(request):
    """Демонстрация работы с cookies"""
    log_visit(request, '/lab7/demo-cookies/')
    
    preferences = get_user_preferences(request)
    form = CookiePreferencesForm(initial=preferences)
    
    if request.method == 'POST':
        form = CookiePreferencesForm(request.POST)
        if form.is_valid():
            # Сохраняем в cookies
            cookie_data = {
                'theme': form.cleaned_data['theme'],
                'language': form.cleaned_data['language'],
                'accept_cookies': form.cleaned_data['accept_cookies'],
            }
            
            response = redirect('lab7:demo_cookies')
            response.set_cookie('user_preferences', json.dumps(cookie_data), max_age=365*24*60*60)  # 1 год
            messages.success(request, 'Настройки сохранены в cookies!')
            return response
    
    # Читаем cookies
    cookie_data = {}
    if 'user_preferences' in request.COOKIES:
        try:
            cookie_data = json.loads(request.COOKIES['user_preferences'])
        except:
            pass
    
    context = {
        'preferences': preferences,
        'form': form,
        'cookie_data': cookie_data,
        'all_cookies': request.COOKIES,
    }
    return render(request, 'demo_cookies.html', context)

def demo_sessions(request):
    """Демонстрация работы с сессиями"""
    log_visit(request, '/lab7/demo-sessions/')
    
    preferences = get_user_preferences(request)
    form = SessionDataForm()
    
    if request.method == 'POST':
        if 'add_data' in request.POST:
            form = SessionDataForm(request.POST)
            if form.is_valid():
                key = form.cleaned_data['key']
                value = form.cleaned_data['value']
                request.session[key] = value
                messages.success(request, f'Данные сохранены в сессию: {key} = {value}')
                return redirect('lab7:demo_sessions')
        
        elif 'clear_session' in request.POST:
            # Очищаем все пользовательские данные сессии, кроме важных
            keys_to_keep = ['user_preferences', '_auth_user_id', '_auth_user_backend', '_auth_user_hash']
            for key in list(request.session.keys()):
                if key not in keys_to_keep:
                    del request.session[key]
            messages.info(request, 'Данные сессии очищены!')
            return redirect('lab7:demo_sessions')
    
    context = {
        'preferences': preferences,
        'form': form,
        'session_id': request.session.session_key,
        'session_data': dict(request.session),
        'session_expiry': request.session.get_expiry_age(),
    }
    return render(request, 'demo_sessions.html', context)

@login_required
def user_preferences_view(request):
    """Управление настройками пользователя"""
    log_visit(request, '/lab7/preferences/')
    
    preferences = get_user_preferences(request)
    user_prefs, created = UserPreferences.objects.get_or_create(user=request.user)
    form = UserPreferencesForm(instance=user_prefs)
    
    if request.method == 'POST':
        form = UserPreferencesForm(request.POST, instance=user_prefs)
        if form.is_valid():
            form.save()
            
            # Обновляем настройки в сессии
            updated_preferences = {
                'theme': form.cleaned_data['theme'],
                'language': form.cleaned_data['language'],
                'notifications_enabled': form.cleaned_data['notifications_enabled'],
                'items_per_page': form.cleaned_data['items_per_page'],
            }
            request.session['user_preferences'] = updated_preferences
            
            messages.success(request, 'Настройки сохранены!')
            return redirect('lab7:user_preferences')
    
    context = {
        'preferences': preferences,
        'form': form,
        'user_prefs': user_prefs,
    }
    return render(request, 'user_preferences.html', context)

def shopping_cart_view(request):
    """Корзина покупок (работа с сессиями)"""
    log_visit(request, '/lab7/shopping-cart/')
    
    preferences = get_user_preferences(request)
    cart = get_or_create_cart(request)
    form = AddToCartForm()
    
    if request.method == 'POST':
        if 'add_item' in request.POST:
            form = AddToCartForm(request.POST)
            if form.is_valid():
                CartItem.objects.create(
                    cart=cart,
                    product_name=form.cleaned_data['product_name'],
                    price=form.cleaned_data['price'],
                    quantity=form.cleaned_data['quantity']
                )
                messages.success(request, 'Товар добавлен в корзину!')
                return redirect('lab7:shopping_cart')
        
        elif 'clear_cart' in request.POST:
            cart.items.all().delete()
            messages.info(request, 'Корзина очищена!')
            return redirect('lab7:shopping_cart')
        
        elif 'remove_item' in request.POST:
            item_id = request.POST.get('item_id')
            try:
                item = CartItem.objects.get(id=item_id, cart=cart)
                item.delete()
                messages.success(request, 'Товар удален из корзины!')
            except CartItem.DoesNotExist:
                messages.error(request, 'Товар не найден!')
            return redirect('lab7:shopping_cart')
    
    context = {
        'preferences': preferences,
        'cart': cart,
        'form': form,
        'cart_items': cart.items.all(),
        'total_price': cart.get_total_price(),
    }
    return render(request, 'shopping_cart.html', context)

def message_board_view(request):
    """Доска сообщений (обмен данными между сессиями)"""
    log_visit(request, '/lab7/message-board/')
    
    preferences = get_user_preferences(request)
    form = MessageForm()
    
    # Получаем сообщения для текущей сессии
    session_messages = Message.objects.filter(session_key=request.session.session_key).order_by('-created_at')
    
    # Помечаем сообщения как прочитанные
    unread_messages = session_messages.filter(is_read=False)
    unread_messages.update(is_read=True)
    
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.session_key = request.session.session_key
            message.expires_at = timezone.now() + timedelta(hours=24)  # Сообщение живет 24 часа
            message.save()
            messages.success(request, 'Сообщение отправлено!')
            return redirect('lab7:message_board')
    
    context = {
        'preferences': preferences,
        'form': form,
        'messages': session_messages,
        'unread_count': unread_messages.count(),
    }
    return render(request, 'message_board.html', context)

@login_required
def user_statistics_view(request):
    """Статистика пользователя"""
    log_visit(request, '/lab7/statistics/')
    
    preferences = get_user_preferences(request)
    
    # Статистика посещений
    user_visits = UserVisit.objects.filter(user=request.user).order_by('-visit_time')[:20]
    visit_stats = {
        'total_visits': user_visits.count(),
        'today_visits': user_visits.filter(visit_time__date=timezone.now().date()).count(),
        'unique_pages': user_visits.values('page_url').distinct().count(),
    }
    
    # Активность по дням
    from django.db.models import Count
    from datetime import datetime, timedelta
    
    last_week = timezone.now() - timedelta(days=7)
    daily_activity = UserVisit.objects.filter(
        user=request.user,
        visit_time__gte=last_week
    ).extra({
        'date': "DATE(visit_time)"
    }).values('date').annotate(count=Count('id')).order_by('date')
    
    context = {
        'preferences': preferences,
        'user_visits': user_visits,
        'visit_stats': visit_stats,
        'daily_activity': daily_activity,
    }
    return render(request, 'user_statistics.html', context)

# ==================== API ЭНДПОИНТЫ ====================

def api_session_info(request):
    """API для получения информации о сессии"""
    session_info = {
        'session_key': request.session.session_key,
        'session_data': dict(request.session),
        'cookies': dict(request.COOKIES),
        'user_authenticated': request.user.is_authenticated,
        'username': request.user.username if request.user.is_authenticated else None,
    }
    return JsonResponse(session_info)

def api_save_preferences(request):
    """API для сохранения настроек"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            preferences = {
                'theme': data.get('theme', 'light'),
                'language': data.get('language', 'ru'),
                'notifications_enabled': data.get('notifications_enabled', True),
            }
            
            # Сохраняем в сессию
            request.session['user_preferences'] = preferences
            
            # Для авторизованных пользователей сохраняем в БД
            if request.user.is_authenticated:
                user_prefs, created = UserPreferences.objects.get_or_create(user=request.user)
                user_prefs.theme = preferences['theme']
                user_prefs.language = preferences['language']
                user_prefs.notifications_enabled = preferences['notifications_enabled']
                user_prefs.save()
            
            return JsonResponse({'status': 'success', 'preferences': preferences})
        
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    
    return JsonResponse({'status': 'error', 'message': 'Only POST allowed'})

# ==================== ОБРАБОТЧИКИ ОШИБОК ====================

def clear_session_data(request):
    """Очистка данных сессии"""
    if 'clear' in request.GET:
        # Очищаем пользовательские данные
        for key in list(request.session.keys()):
            if not key.startswith('_'):
                del request.session[key]
        messages.info(request, 'Данные сессии очищены!')
    
    return redirect('lab7:demo_sessions')