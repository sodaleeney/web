from django.contrib import admin
from django.contrib.auth.models import Group, User
from django.contrib.auth.admin import UserAdmin
from .models import UserProfile, ProtectedResource, AccessLog

# Расширяем стандартную админку User
class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Профиль'

class CustomUserAdmin(UserAdmin):
    inlines = (UserProfileInline,)

# Перерегистрируем UserAdmin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'department', 'position', 'phone']
    list_filter = ['department', 'position']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'department']
    readonly_fields = ['user']

@admin.register(ProtectedResource)
class ProtectedResourceAdmin(admin.ModelAdmin):
    list_display = ['name', 'resource_type', 'url_name', 'is_active', 'created_at']
    list_filter = ['resource_type', 'is_active', 'created_at']
    search_fields = ['name', 'description', 'url_name']
    list_editable = ['is_active']

@admin.register(AccessLog)
class AccessLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'resource', 'access_time', 'ip_address', 'success']
    list_filter = ['resource', 'success', 'access_time']
    search_fields = ['user__username', 'resource__name', 'ip_address']
    readonly_fields = ['user', 'resource', 'access_time', 'ip_address', 'user_agent']
    date_hierarchy = 'access_time'

# Создаем группы по умолчанию
def create_default_groups():
    groups = ['Администраторы', 'Преподаватели', 'Студенты']
    for group_name in groups:
        Group.objects.get_or_create(name=group_name)

# Вызываем при загрузке админки
create_default_groups()