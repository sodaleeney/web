from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import json

class Book(models.Model):
    """Модель книги для демонстрации работы с API"""
    GENRE_CHOICES = [
        ('fiction', 'Художественная литература'),
        ('science', 'Научная литература'),
        ('tech', 'Техническая литература'),
        ('education', 'Образовательная'),
        ('other', 'Другое'),
    ]
    
    title = models.CharField(max_length=200, verbose_name="Название")
    author = models.CharField(max_length=100, verbose_name="Автор")
    genre = models.CharField(max_length=20, choices=GENRE_CHOICES, verbose_name="Жанр")
    description = models.TextField(verbose_name="Описание", blank=True)
    publication_year = models.IntegerField(verbose_name="Год издания")
    isbn = models.CharField(max_length=20, verbose_name="ISBN", blank=True)
    page_count = models.IntegerField(verbose_name="Количество страниц", null=True, blank=True)
    cover_image = models.ImageField(upload_to='book_covers/', null=True, blank=True, verbose_name="Обложка")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена", default=0)
    in_stock = models.BooleanField(default=True, verbose_name="В наличии")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    def __str__(self):
        return f"{self.title} - {self.author}"
    
    class Meta:
        verbose_name = "Книга"
        verbose_name_plural = "Книги"
        ordering = ['-created_at']

class Reader(models.Model):
    """Модель читателя"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    favorite_genres = models.JSONField(default=list, verbose_name="Любимые жанры")
    reading_goals = models.JSONField(default=dict, verbose_name="Цели чтения")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата регистрации")
    
    def __str__(self):
        return self.user.username
    
    class Meta:
        verbose_name = "Читатель"
        verbose_name_plural = "Читатели"

class ReadingProgress(models.Model):
    """Прогресс чтения книги"""
    reader = models.ForeignKey(Reader, on_delete=models.CASCADE, verbose_name="Читатель")
    book = models.ForeignKey(Book, on_delete=models.CASCADE, verbose_name="Книга")
    current_page = models.IntegerField(default=0, verbose_name="Текущая страница")
    is_finished = models.BooleanField(default=False, verbose_name="Прочитана")
    start_date = models.DateTimeField(auto_now_add=True, verbose_name="Дата начала")
    finish_date = models.DateTimeField(null=True, blank=True, verbose_name="Дата окончания")
    rating = models.IntegerField(null=True, blank=True, verbose_name="Оценка (1-5)")
    notes = models.TextField(blank=True, verbose_name="Заметки")
    
    def progress_percentage(self):
        if self.book.page_count and self.book.page_count > 0:
            return min(100, int((self.current_page / self.book.page_count) * 100))
        return 0
    
    def __str__(self):
        return f"{self.reader.user.username} - {self.book.title}"
    
    class Meta:
        verbose_name = "Прогресс чтения"
        verbose_name_plural = "Прогрессы чтения"
        unique_together = ['reader', 'book']

class BookReview(models.Model):
    """Отзывы о книгах"""
    reader = models.ForeignKey(Reader, on_delete=models.CASCADE, verbose_name="Читатель")
    book = models.ForeignKey(Book, on_delete=models.CASCADE, verbose_name="Книга")
    rating = models.IntegerField(verbose_name="Оценка (1-5)")
    title = models.CharField(max_length=200, verbose_name="Заголовок отзыва")
    content = models.TextField(verbose_name="Текст отзыва")
    is_approved = models.BooleanField(default=False, verbose_name="Одобрен")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    def __str__(self):
        return f"{self.title} - {self.reader.user.username}"
    
    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ['-created_at']

class APIRequestLog(models.Model):
    """Лог API запросов для мониторинга"""
    endpoint = models.CharField(max_length=500, verbose_name="Эндпоинт")
    method = models.CharField(max_length=10, verbose_name="HTTP метод")
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Пользователь")
    ip_address = models.GenericIPAddressField(verbose_name="IP адрес")
    user_agent = models.TextField(verbose_name="User Agent")
    request_data = models.JSONField(null=True, blank=True, verbose_name="Данные запроса")
    response_status = models.IntegerField(verbose_name="Статус ответа")
    response_time = models.FloatField(verbose_name="Время ответа (мс)")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="Время запроса")
    
    def __str__(self):
        return f"{self.method} {self.endpoint} - {self.response_status}"
    
    class Meta:
        verbose_name = "Лог API запроса"
        verbose_name_plural = "Логи API запросов"
        ordering = ['-timestamp']