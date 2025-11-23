from django.shortcuts import render
from django.http import HttpResponse
from .models import Book  # импортируем нашу модель

def hello(request):
    return HttpResponse("Hello, Django!")

def index(request):
    # Получаем все книги из базы данных
    books = Book.objects.all()
    
    # Считаем статистику
    total_books = books.count()
    read_books = books.filter(is_read=True).count()
    
    context = {
        'total_books': total_books,
        'read_books': read_books,
        'books': books
    }
    return render(request, 'index.html', context)