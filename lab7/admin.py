from django.contrib import admin
from .models import UserPreferences, ShoppingCart, CartItem, UserVisit, Message

@admin.register(UserPreferences)
class UserPreferencesAdmin(admin.ModelAdmin):
    list_display = ['user', 'theme', 'language', 'notifications_enabled', 'last_activity']
    list_filter = ['theme', 'language', 'notifications_enabled']
    search_fields = ['user__username']
    readonly_fields = ['last_activity']

@admin.register(ShoppingCart)
class ShoppingCartAdmin(admin.ModelAdmin):
    list_display = ['user', 'session_key', 'get_items_count', 'get_total_price', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'session_key']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ['cart', 'product_name', 'price', 'quantity', 'get_total_price', 'added_at']
    list_filter = ['added_at']
    search_fields = ['product_name', 'cart__user__username']
    readonly_fields = ['added_at']

@admin.register(UserVisit)
class UserVisitAdmin(admin.ModelAdmin):
    list_display = ['user', 'session_key', 'ip_address', 'visit_time', 'page_url']
    list_filter = ['visit_time', 'page_url']
    search_fields = ['user__username', 'ip_address', 'page_url']
    readonly_fields = ['visit_time']
    date_hierarchy = 'visit_time'

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['session_key', 'message_type', 'content_short', 'created_at', 'is_read']
    list_filter = ['message_type', 'is_read', 'created_at']
    search_fields = ['content', 'session_key']
    readonly_fields = ['created_at']
    
    def content_short(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_short.short_description = 'Содержание'