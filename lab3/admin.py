from django.contrib import admin
from .models import Book, Reader

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at', 'author']
    search_fields = ['title', 'author']
    list_editable = ['is_read']
    date_hierarchy = 'created_at'

@admin.register(Reader)
class ReaderAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'registration_date']
    search_fields = ['name', 'email']
    date_hierarchy = 'registration_date'