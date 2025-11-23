from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q, Avg, Count
import json
from datetime import datetime, timedelta
from .models import Book, Reader, ReadingProgress, BookReview, APIRequestLog

# ==================== УТИЛИТЫ ====================

def log_api_request(request, endpoint, response_status, response_time, request_data=None):
    """Логирование API запросов"""
    APIRequestLog.objects.create(
        endpoint=endpoint,
        method=request.method,
        user=request.user if request.user.is_authenticated else None,
        ip_address=get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', ''),
        request_data=request_data,
        response_status=response_status,
        response_time=response_time
    )

def get_client_ip(request):
    """Получение IP адреса клиента"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

def api_response(data, status=200):
    """Универсальный ответ API"""
    response = JsonResponse(data, status=status)
    response['Access-Control-Allow-Origin'] = '*'
    response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
    response['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
    return response

# ==================== ОСНОВНЫЕ ПРЕДСТАВЛЕНИЯ ====================

def lab8_home(request):
    """Главная страница лабораторной работы №8"""
    # Статистика для главной страницы
    stats = {
        'total_books': Book.objects.count(),
        'total_reviews': BookReview.objects.count(),
        'active_readers': Reader.objects.count(),
        'average_rating': BookReview.objects.aggregate(avg=Avg('rating'))['avg'] or 0,
    }
    
    # Последние книги
    recent_books = Book.objects.all().order_by('-created_at')[:6]
    
    # Лучшие книги по рейтингу
    top_books = Book.objects.annotate(
        avg_rating=Avg('bookreview__rating'),
        review_count=Count('bookreview')
    ).filter(review_count__gte=1).order_by('-avg_rating')[:6]
    
    context = {
        'stats': stats,
        'recent_books': recent_books,
        'top_books': top_books,
    }
    return render(request, 'lab8_home.html', context)

def book_catalog(request):
    """Каталог книг с современным интерфейсом"""
    books = Book.objects.all().order_by('-created_at')
    
    # Фильтрация
    genre = request.GET.get('genre', '')
    search = request.GET.get('search', '')
    
    if genre:
        books = books.filter(genre=genre)
    if search:
        books = books.filter(
            Q(title__icontains=search) | 
            Q(author__icontains=search) |
            Q(description__icontains=search)
        )
    
    # Пагинация
    paginator = Paginator(books, 12)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'genres': Book.GENRE_CHOICES,
        'current_genre': genre,
        'search_query': search,
    }
    return render(request, 'book_catalog.html', context)

def book_detail(request, book_id):
    """Детальная страница книги"""
    book = Book.objects.get(id=book_id)
    reviews = BookReview.objects.filter(book=book, is_approved=True).order_by('-created_at')
    
    # Статистика книги
    book_stats = BookReview.objects.filter(book=book).aggregate(
        avg_rating=Avg('rating'),
        review_count=Count('id')
    )
    
    context = {
        'book': book,
        'reviews': reviews,
        'book_stats': book_stats,
    }
    return render(request, 'book_detail.html', context)

@login_required
def reader_dashboard(request):
    """Дашборд читателя"""
    reader, created = Reader.objects.get_or_create(user=request.user)
    
    # Прогресс чтения
    reading_progress = ReadingProgress.objects.filter(reader=reader).select_related('book')
    
    # Статистика читателя
    stats = {
        'books_reading': reading_progress.filter(is_finished=False).count(),
        'books_finished': reading_progress.filter(is_finished=True).count(),
        'total_pages_read': sum(progress.current_page for progress in reading_progress),
        'average_rating': BookReview.objects.filter(reader=reader).aggregate(avg=Avg('rating'))['avg'] or 0,
    }
    
    context = {
        'reader': reader,
        'reading_progress': reading_progress,
        'stats': stats,
    }
    return render(request, 'reader_dashboard.html', context)

# ==================== API ЭНДПОИНТЫ ====================

@csrf_exempt
@require_http_methods(["GET", "POST"])
def api_books(request):
    """API для работы с книгами"""
    start_time = datetime.now()
    
    try:
        if request.method == 'GET':
            # Получение списка книг
            books = Book.objects.all().order_by('-created_at')
            
            # Фильтрация
            genre = request.GET.get('genre', '')
            search = request.GET.get('search', '')
            limit = int(request.GET.get('limit', 20))
            
            if genre:
                books = books.filter(genre=genre)
            if search:
                books = books.filter(
                    Q(title__icontains=search) | 
                    Q(author__icontains=search)
                )
            
            books = books[:limit]
            
            books_data = []
            for book in books:
                books_data.append({
                    'id': book.id,
                    'title': book.title,
                    'author': book.author,
                    'genre': book.get_genre_display(),
                    'genre_code': book.genre,
                    'publication_year': book.publication_year,
                    'price': float(book.price),
                    'in_stock': book.in_stock,
                    'cover_image': book.cover_image.url if book.cover_image else None,
                })
            
            response_data = {
                'status': 'success',
                'count': len(books_data),
                'books': books_data
            }
            
            # Логируем запрос
            log_api_request(
                request, 
                '/api/books/', 
                200, 
                (datetime.now() - start_time).total_seconds() * 1000
            )
            
            return api_response(response_data)
        
        elif request.method == 'POST':
            # Создание новой книги (только для авторизованных пользователей)
            if not request.user.is_authenticated:
                return api_response({'error': 'Authentication required'}, 401)
            
            data = json.loads(request.body)
            book = Book.objects.create(
                title=data['title'],
                author=data['author'],
                genre=data.get('genre', 'other'),
                description=data.get('description', ''),
                publication_year=data.get('publication_year', datetime.now().year),
                price=data.get('price', 0),
                in_stock=data.get('in_stock', True)
            )
            
            response_data = {
                'status': 'success',
                'message': 'Book created successfully',
                'book_id': book.id
            }
            
            log_api_request(
                request, 
                '/api/books/', 
                201, 
                (datetime.now() - start_time).total_seconds() * 1000,
                data
            )
            
            return api_response(response_data, 201)
    
    except Exception as e:
        log_api_request(
            request, 
            '/api/books/', 
            500, 
            (datetime.now() - start_time).total_seconds() * 1000
        )
        return api_response({'error': str(e)}, 500)

@csrf_exempt
@require_http_methods(["GET", "PUT", "DELETE"])
def api_book_detail(request, book_id):
    """API для работы с конкретной книгой"""
    start_time = datetime.now()
    
    try:
        book = Book.objects.get(id=book_id)
        
        if request.method == 'GET':
            # Получение информации о книге
            reviews = BookReview.objects.filter(book=book, is_approved=True)
            review_stats = reviews.aggregate(
                avg_rating=Avg('rating'),
                review_count=Count('id')
            )
            
            book_data = {
                'id': book.id,
                'title': book.title,
                'author': book.author,
                'genre': book.get_genre_display(),
                'genre_code': book.genre,
                'description': book.description,
                'publication_year': book.publication_year,
                'isbn': book.isbn,
                'page_count': book.page_count,
                'price': float(book.price),
                'in_stock': book.in_stock,
                'cover_image': book.cover_image.url if book.cover_image else None,
                'created_at': book.created_at.isoformat(),
                'review_stats': review_stats,
            }
            
            log_api_request(
                request, 
                f'/api/books/{book_id}/', 
                200, 
                (datetime.now() - start_time).total_seconds() * 1000
            )
            
            return api_response({'status': 'success', 'book': book_data})
        
        elif request.method == 'PUT':
            # Обновление книги
            if not request.user.is_authenticated:
                return api_response({'error': 'Authentication required'}, 401)
            
            data = json.loads(request.body)
            for field in ['title', 'author', 'genre', 'description', 'publication_year', 'price', 'in_stock']:
                if field in data:
                    setattr(book, field, data[field])
            book.save()
            
            log_api_request(
                request, 
                f'/api/books/{book_id}/', 
                200, 
                (datetime.now() - start_time).total_seconds() * 1000,
                data
            )
            
            return api_response({'status': 'success', 'message': 'Book updated successfully'})
        
        elif request.method == 'DELETE':
            # Удаление книги
            if not request.user.is_authenticated:
                return api_response({'error': 'Authentication required'}, 401)
            
            book.delete()
            
            log_api_request(
                request, 
                f'/api/books/{book_id}/', 
                200, 
                (datetime.now() - start_time).total_seconds() * 1000
            )
            
            return api_response({'status': 'success', 'message': 'Book deleted successfully'})
    
    except Book.DoesNotExist:
        log_api_request(
            request, 
            f'/api/books/{book_id}/', 
            404, 
            (datetime.now() - start_time).total_seconds() * 1000
        )
        return api_response({'error': 'Book not found'}, 404)
    except Exception as e:
        log_api_request(
            request, 
            f'/api/books/{book_id}/', 
            500, 
            (datetime.now() - start_time).total_seconds() * 1000
        )
        return api_response({'error': str(e)}, 500)

@csrf_exempt
@require_http_methods(["GET", "POST"])
def api_reviews(request, book_id=None):
    """API для работы с отзывами"""
    start_time = datetime.now()
    
    try:
        if request.method == 'GET':
            if book_id:
                # Отзывы для конкретной книги
                reviews = BookReview.objects.filter(book_id=book_id, is_approved=True).order_by('-created_at')
            else:
                # Все отзывы
                reviews = BookReview.objects.filter(is_approved=True).order_by('-created_at')[:50]
            
            reviews_data = []
            for review in reviews:
                reviews_data.append({
                    'id': review.id,
                    'book_title': review.book.title,
                    'book_id': review.book.id,
                    'reader_name': review.reader.user.username,
                    'rating': review.rating,
                    'title': review.title,
                    'content': review.content,
                    'created_at': review.created_at.isoformat(),
                })
            
            response_data = {
                'status': 'success',
                'count': len(reviews_data),
                'reviews': reviews_data
            }
            
            endpoint = f'/api/reviews/{book_id}/' if book_id else '/api/reviews/'
            log_api_request(
                request, 
                endpoint, 
                200, 
                (datetime.now() - start_time).total_seconds() * 1000
            )
            
            return api_response(response_data)
        
        elif request.method == 'POST':
            # Создание нового отзыва
            if not request.user.is_authenticated:
                return api_response({'error': 'Authentication required'}, 401)
            
            data = json.loads(request.body)
            reader, created = Reader.objects.get_or_create(user=request.user)
            
            review = BookReview.objects.create(
                reader=reader,
                book_id=data['book_id'],
                rating=data['rating'],
                title=data['title'],
                content=data['content'],
                is_approved=False  # Требует модерации
            )
            
            response_data = {
                'status': 'success',
                'message': 'Review submitted for moderation',
                'review_id': review.id
            }
            
            endpoint = f'/api/reviews/{data["book_id"]}/' if 'book_id' in data else '/api/reviews/'
            log_api_request(
                request, 
                endpoint, 
                201, 
                (datetime.now() - start_time).total_seconds() * 1000,
                data
            )
            
            return api_response(response_data, 201)
    
    except Exception as e:
        endpoint = f'/api/reviews/{book_id}/' if book_id else '/api/reviews/'
        log_api_request(
            request, 
            endpoint, 
            500, 
            (datetime.now() - start_time).total_seconds() * 1000
        )
        return api_response({'error': str(e)}, 500)

@csrf_exempt
@require_http_methods(["GET"])
def api_statistics(request):
    """API для получения статистики"""
    start_time = datetime.now()
    
    try:
        # Общая статистика
        total_books = Book.objects.count()
        total_reviews = BookReview.objects.count()
        total_readers = Reader.objects.count()
        
        # Статистика по жанрам
        genre_stats = Book.objects.values('genre').annotate(
            count=Count('id'),
            avg_rating=Avg('bookreview__rating')
        )
        
        # Популярные книги
        popular_books = Book.objects.annotate(
            review_count=Count('bookreview'),
            avg_rating=Avg('bookreview__rating')
        ).filter(review_count__gte=1).order_by('-review_count')[:10]
        
        popular_books_data = []
        for book in popular_books:
            popular_books_data.append({
                'id': book.id,
                'title': book.title,
                'author': book.author,
                'review_count': book.review_count,
                'avg_rating': float(book.avg_rating or 0),
            })
        
        response_data = {
            'status': 'success',
            'statistics': {
                'total_books': total_books,
                'total_reviews': total_reviews,
                'total_readers': total_readers,
                'genre_stats': list(genre_stats),
                'popular_books': popular_books_data,
            }
        }
        
        log_api_request(
            request, 
            '/api/statistics/', 
            200, 
            (datetime.now() - start_time).total_seconds() * 1000
        )
        
        return api_response(response_data)
    
    except Exception as e:
        log_api_request(
            request, 
            '/api/statistics/', 
            500, 
            (datetime.now() - start_time).total_seconds() * 1000
        )
        return api_response({'error': str(e)}, 500)

# ==================== ДЕМОНСТРАЦИОННЫЕ СТРАНИЦЫ ====================

def api_demo(request):
    """Демонстрационная страница API"""
    return render(request, 'api_demo.html')

def modern_ui_demo(request):
    """Демонстрация современного UI"""
    return render(request, 'modern_ui_demo.html')