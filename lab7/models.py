from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import json

class UserPreferences(models.Model):
    """Настройки пользователя (хранятся в сессии и cookies)"""
    THEME_CHOICES = [
        ('light', 'Светлая'),
        ('dark', 'Темная'),
        ('blue', 'Синяя'),
        ('green', 'Зеленая'),
    ]
    
    LANGUAGE_CHOICES = [
        ('ru', 'Русский'),
        ('en', 'English'),
        ('de', 'Deutsch'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    theme = models.CharField(max_length=20, choices=THEME_CHOICES, default='light', verbose_name="Тема оформления")
    language = models.CharField(max_length=10, choices=LANGUAGE_CHOICES, default='ru', verbose_name="Язык")
    notifications_enabled = models.BooleanField(default=True, verbose_name="Уведомления включены")
    items_per_page = models.IntegerField(default=10, verbose_name="Элементов на странице")
    last_activity = models.DateTimeField(auto_now=True, verbose_name="Последняя активность")
    
    def __str__(self):
        return f"Настройки {self.user.username}"
    
    class Meta:
        verbose_name = "Настройки пользователя"
        verbose_name_plural = "Настройки пользователей"

class ShoppingCart(models.Model):
    """Корзина покупок (демонстрация работы с сессиями)"""
    session_key = models.CharField(max_length=40, db_index=True, verbose_name="Ключ сессии")
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Пользователь")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    def get_items_count(self):
        return self.items.count()
    
    def get_total_price(self):
        return sum(item.get_total_price() for item in self.items.all())
    
    def __str__(self):
        user_info = self.user.username if self.user else "Аноним"
        return f"Корзина ({user_info}) - {self.get_items_count()} items"
    
    class Meta:
        verbose_name = "Корзина покупок"
        verbose_name_plural = "Корзины покупок"

class CartItem(models.Model):
    """Элемент корзины"""
    cart = models.ForeignKey(ShoppingCart, on_delete=models.CASCADE, related_name='items', verbose_name="Корзина")
    product_name = models.CharField(max_length=200, verbose_name="Название товара")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    quantity = models.IntegerField(default=1, verbose_name="Количество")
    added_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата добавления")
    
    def get_total_price(self):
        return self.price * self.quantity
    
    def __str__(self):
        return f"{self.product_name} x{self.quantity}"
    
    class Meta:
        verbose_name = "Элемент корзины"
        verbose_name_plural = "Элементы корзины"

class UserVisit(models.Model):
    """Статистика посещений пользователя"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    session_key = models.CharField(max_length=40, verbose_name="Ключ сессии")
    ip_address = models.GenericIPAddressField(verbose_name="IP адрес")
    user_agent = models.TextField(verbose_name="User Agent")
    visit_time = models.DateTimeField(auto_now_add=True, verbose_name="Время посещения")
    page_url = models.CharField(max_length=500, verbose_name="URL страницы")
    stay_duration = models.IntegerField(default=0, verbose_name="Длительность пребывания (сек)")
    
    def __str__(self):
        return f"{self.user.username} - {self.visit_time.strftime('%d.%m.%Y %H:%M')}"
    
    class Meta:
        verbose_name = "Посещение пользователя"
        verbose_name_plural = "Посещения пользователей"
        ordering = ['-visit_time']

class Message(models.Model):
    """Сообщения между сессиями (аналог чата)"""
    MESSAGE_TYPES = [
        ('info', 'Информация'),
        ('warning', 'Предупреждение'),
        ('error', 'Ошибка'),
        ('success', 'Успех'),
    ]
    
    session_key = models.CharField(max_length=40, verbose_name="Ключ сессии")
    message_type = models.CharField(max_length=20, choices=MESSAGE_TYPES, default='info', verbose_name="Тип сообщения")
    content = models.TextField(verbose_name="Содержание сообщения")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    is_read = models.BooleanField(default=False, verbose_name="Прочитано")
    expires_at = models.DateTimeField(null=True, blank=True, verbose_name="Истекает")
    
    def __str__(self):
        return f"{self.get_message_type_display()}: {self.content[:50]}..."
    
    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"
        ordering = ['-created_at']