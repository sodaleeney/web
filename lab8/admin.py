from django.contrib import admin
from .models import Book, Reader, ReadingProgress, BookReview, APIRequestLog

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'genre', 'publication_year', 'price', 'in_stock', 'created_at']
    list_filter = ['genre', 'in_stock', 'created_at']
    search_fields = ['title', 'author', 'description']
    list_editable = ['price', 'in_stock']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Reader)
class ReaderAdmin(admin.ModelAdmin):
    list_display = ['user', 'created_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at']

@admin.register(ReadingProgress)
class ReadingProgressAdmin(admin.ModelAdmin):
    list_display = ['reader', 'book', 'current_page', 'is_finished', 'start_date']
    list_filter = ['is_finished', 'start_date']
    search_fields = ['reader__user__username', 'book__title']
    readonly_fields = ['start_date']

@admin.register(BookReview)
class BookReviewAdmin(admin.ModelAdmin):
    list_display = ['book', 'reader', 'rating', 'title', 'is_approved', 'created_at']
    list_filter = ['rating', 'is_approved', 'created_at']
    search_fields = ['book__title', 'reader__user__username', 'title', 'content']
    list_editable = ['is_approved']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(APIRequestLog)
class APIRequestLogAdmin(admin.ModelAdmin):
    list_display = ['endpoint', 'method', 'user', 'response_status', 'response_time', 'timestamp']
    list_filter = ['method', 'response_status', 'timestamp']
    search_fields = ['endpoint', 'user__username', 'ip_address']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'