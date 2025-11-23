from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class UserProfile(models.Model):
    """Расширенный профиль пользователя"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    phone = models.CharField(max_length=20, blank=True, verbose_name="Телефон")
    department = models.CharField(max_length=100, blank=True, verbose_name="Отдел")
    position = models.CharField(max_length=100, blank=True, verbose_name="Должность")
    birth_date = models.DateField(null=True, blank=True, verbose_name="Дата рождения")
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True, verbose_name="Аватар")
    
    def __str__(self):
        return f"{self.user.username} - {self.position}"
    
    class Meta:
        verbose_name = "Профиль пользователя"
        verbose_name_plural = "Профили пользователей"

class ProtectedResource(models.Model):
    """Защищенные ресурсы (аналог JSP страниц из лабы 5)"""
    RESOURCE_TYPES = [
        ('student', 'Данные студентов'),
        ('course', 'Данные курсов'),
        ('grade', 'Оценки'),
        ('admin', 'Администрирование'),
    ]
    
    name = models.CharField(max_length=200, verbose_name="Название ресурса")
    description = models.TextField(verbose_name="Описание ресурса")
    resource_type = models.CharField(max_length=20, choices=RESOURCE_TYPES, verbose_name="Тип ресурса")
    url_name = models.CharField(max_length=100, verbose_name="Имя URL")
    is_active = models.BooleanField(default=True, verbose_name="Активен")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Защищенный ресурс"
        verbose_name_plural = "Защищенные ресурсы"

class AccessLog(models.Model):
    """Лог доступа к защищенным ресурсам"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    resource = models.ForeignKey(ProtectedResource, on_delete=models.CASCADE, verbose_name="Ресурс")
    access_time = models.DateTimeField(auto_now_add=True, verbose_name="Время доступа")
    ip_address = models.GenericIPAddressField(verbose_name="IP адрес")
    user_agent = models.TextField(verbose_name="User Agent")
    success = models.BooleanField(default=True, verbose_name="Успешный доступ")
    
    def __str__(self):
        status = "✅" if self.success else "❌"
        return f"{status} {self.user.username} - {self.resource.name} - {self.access_time}"
    
    class Meta:
        verbose_name = "Лог доступа"
        verbose_name_plural = "Логи доступа"
        ordering = ['-access_time']