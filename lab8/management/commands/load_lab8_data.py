from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from lab8.models import Book, Reader

class Command(BaseCommand):
    help = 'Load sample data for lab8'
    
    def handle(self, *args, **options):
        # Очищаем существующие данные
        Book.objects.all().delete()
        
        # Создаем тестовые книги
        books_data = [
            {
                'title': 'Мастер и Маргарита',
                'author': 'Михаил Булгаков',
                'genre': 'fiction',
                'description': 'Великий роман о добре и зле, любви и творчестве.',
                'publication_year': 1967,
                'price': 450.00,
                'in_stock': True
            },
            {
                'title': 'Преступление и наказание',
                'author': 'Федор Достоевский', 
                'genre': 'fiction',
                'description': 'Психологический роман о моральных дилеммах и redemption.',
                'publication_year': 1866,
                'price': 380.00,
                'in_stock': True
            },
            {
                'title': 'Python для начинающих',
                'author': 'Джон Смит',
                'genre': 'tech', 
                'description': 'Полное руководство по программированию на Python.',
                'publication_year': 2023,
                'price': 1200.00,
                'in_stock': True
            },
            {
                'title': 'Искусство войны',
                'author': 'Сунь-цзы',
                'genre': 'education',
                'description': 'Древний трактат о военной стратегии и тактике.',
                'publication_year': -500,
                'price': 280.00,
                'in_stock': False
            },
            {
                'title': 'Краткая история времени',
                'author': 'Стивен Хокинг',
                'genre': 'science',
                'description': 'Популярное изложение космологии и теории относительности.',
                'publication_year': 1988,
                'price': 560.00,
                'in_stock': True
            },
            {
                'title': '1984',
                'author': 'Джордж Оруэлл',
                'genre': 'fiction',
                'description': 'Антиутопический роман о тоталитарном обществе.',
                'publication_year': 1949,
                'price': 420.00,
                'in_stock': True
            }
        ]
        
        for book_data in books_data:
            book = Book.objects.create(**book_data)
            self.stdout.write(f'✅ Создана книга: {book.title}')
        
        self.stdout.write(self.style.SUCCESS('🎉 Тестовые данные загружены!'))
        self.stdout.write(f'📚 Всего книг: {Book.objects.count()}')