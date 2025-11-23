from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import reverse
from django.contrib import messages
from .models import Book, Reader
from .forms import BookForm, ReaderForm, SimpleReaderForm

# Аналог сервлета - обработка GET параметров
def book_list(request):
    """Страница со списком книг (аналог сервлета из лабы 3)"""
    # Получаем параметр name из GET запроса (аналог request.getParameter() в сервлетах)
    reader_name = request.GET.get('name', 'гость')
    
    # Получаем все книги из базы данных
    books = Book.objects.all()
    
    context = {
        'reader_name': reader_name,
        'books': books
    }
    return render(request, 'book_list.html', context)

# Аналог doPost - обработка POST запросов
def add_book(request):
    """Форма для добавления новой книги (аналог doPost)"""
    if request.method == 'POST':
        # Обработка POST запроса (аналог doPost в сервлетах)
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()  # Сохраняем книгу в базе данных
            messages.success(request, 'Книга успешно добавлена!')
            return redirect('lab3:book_list')
    else:
        # Показ формы для GET запроса (аналог doGet)
        form = BookForm()
    
    return render(request, 'add_book.html', {'form': form})

# Работа с формами и перенаправлением
def reader_info(request):
    """Форма для ввода информации о читателе"""
    if request.method == 'POST':
        form = ReaderForm(request.POST)
        if form.is_valid():
            reader = form.save()  # Сохраняем читателя в базе
            # Перенаправляем на страницу списка книг с параметром имени
            return redirect(f'{reverse("lab3:book_list")}?name={reader.name}')
    else:
        form = ReaderForm()
    
    return render(request, 'reader_info.html', {'form': form})

# Использование сессий (аналог HttpSession)
def process_reader(request):
    """Обработка данных читателя с использованием сессий"""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if name:
            # Сохраняем имя в сессии (аналог request.getSession().setAttribute())
            request.session['reader_name'] = name
            request.session['visit_count'] = request.session.get('visit_count', 0) + 1
            messages.success(request, f'Добро пожаловать, {name}! Имя сохранено в сессии.')
            return redirect('lab3:book_list_session')
        else:
            messages.error(request, 'Ошибка: Необходимо ввести имя')
            return render(request, 'process_reader.html')
    
    # GET запрос - показываем форму
    return render(request, 'process_reader.html', {
        'reader_name': request.session.get('reader_name', ''),
        'visit_count': request.session.get('visit_count', 0)
    })
def book_list_session(request):
    """Список книг с использованием сессии"""
    # Получаем данные из сессии (аналог request.getSession().getAttribute())
    reader_name = request.session.get('reader_name', 'гость')
    visit_count = request.session.get('visit_count', 0)
    
    books = Book.objects.all()
    
    context = {
        'reader_name': reader_name,
        'visit_count': visit_count,
        'books': books
    }
    return render(request, 'book_list_session.html', context)

def clear_session(request):
    """Очистка сессии (аналог session.invalidate())"""
    request.session.flush()  # Очищаем сессию
    messages.info(request, 'Сессия очищена')
    return redirect('lab3:process_reader')

# Главная страница лабораторной работы
def lab3_home(request):
    """Главная страница лабораторной работы №3"""
    return render(request, 'lab3_home.html')