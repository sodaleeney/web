from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.utils.translation import gettext as _
from django.utils.translation import get_language, activate
from django.contrib import messages
from .models import InternationalBook, Reader
from .forms import InternationalBookForm, ReaderForm, LanguageForm

def set_language(request):
    """Установка языка и перенаправление обратно"""
    if request.method == 'POST':
        language = request.POST.get('language', 'ru')
        # Активируем выбранный язык для текущей сессии
        activate(language)
        request.session['django_language'] = language
        messages.success(request, _('Язык изменен на {}').format(_('Русский') if language == 'ru' else _('Английский')))
    
    # Перенаправляем обратно на предыдущую страницу или на главную
    redirect_url = request.META.get('HTTP_REFERER', 'lab4:lab4_home')
    return redirect(redirect_url)

def lab4_home(request):
    """Главная страница лабораторной работы №4"""
    language_form = LanguageForm(initial={'language': get_language()})
    
    context = {
        'language_form': language_form,
        'current_language': get_language(),
    }
    return render(request, 'lab4_home.html', context)

def book_list(request):
    """Список книг с поддержкой интернационализации"""
    books = InternationalBook.objects.all()
    language_form = LanguageForm(initial={'language': get_language()})
    
    # Пример локализованных сообщений
    welcome_message = _('Добро пожаловать в нашу международную библиотеку!')
    books_count = _('Всего книг в библиотеке: {}').format(books.count())
    
    context = {
        'books': books,
        'welcome_message': welcome_message,
        'books_count': books_count,
        'language_form': language_form,
        'current_language': get_language(),
    }
    return render(request, 'book_list.html', context)

def add_book(request):
    """Добавление книги с интернационализированной формой"""
    if request.method == 'POST':
        form = InternationalBookForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _('Книга успешно добавлена!'))
            return redirect('lab4:book_list')
    else:
        form = InternationalBookForm()
    
    language_form = LanguageForm(initial={'language': get_language()})
    
    context = {
        'form': form,
        'language_form': language_form,
        'current_language': get_language(),
    }
    return render(request, 'add_book.html', context)

def reader_profile(request):
    """Профиль читателя с выбором языка"""
    if request.method == 'POST':
        form = ReaderForm(request.POST)
        if form.is_valid():
            reader = form.save()
            # Устанавливаем язык предпочтений читателя
            activate(reader.language)
            request.session['django_language'] = reader.language
            messages.success(request, _('Профиль читателя создан! Язык установлен: {}').format(
                _('Русский') if reader.language == 'ru' else _('Английский')
            ))
            return redirect('lab4:book_list')
    else:
        form = ReaderForm()
    
    language_form = LanguageForm(initial={'language': get_language()})
    
    context = {
        'form': form,
        'language_form': language_form,
        'current_language': get_language(),
    }
    return render(request, 'reader_profile.html', context)

def international_demo(request):
    """Демонстрация различных аспектов интернационализации"""
    from django.utils import timezone
    from decimal import Decimal
    
    # Локализация дат и чисел
    current_date = timezone.now()
    sample_number = Decimal('1234567.89')
    
    # Примеры переведенных строк
    translated_strings = {
        'welcome': _('Добро пожаловать'),
        'books': _('Книги'),
        'readers': _('Читатели'),
        'add_book': _('Добавить книгу'),
        'profile': _('Профиль'),
        'description': _('Описание'),
        'author': _('Автор'),
    }
    
    language_form = LanguageForm(initial={'language': get_language()})
    
    context = {
        'current_date': current_date,
        'sample_number': sample_number,
        'translated_strings': translated_strings,
        'language_form': language_form,
        'current_language': get_language(),
    }
    return render(request, 'international_demo.html', context)