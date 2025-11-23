from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import InternationalBook, Reader

@admin.register(InternationalBook)
class InternationalBookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at', 'author']
    search_fields = ['title', 'author', 'description']
    list_editable = ['is_read']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        (_('Basic information'), {
            'fields': ('title', 'author', 'description')
        }),
        (_('Status'), {
            'fields': ('is_read',)
        }),
    )

@admin.register(Reader)
class ReaderAdmin(admin.ModelAdmin):
    list_display = ['name', 'country', 'language', 'get_language_display']
    list_filter = ['country', 'language']
    search_fields = ['name', 'country']
    
    def get_language_display(self, obj):
        return _('Russian') if obj.language == 'ru' else _('English')
    get_language_display.short_description = _('Language')