from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from lab6.models import ProtectedResource

class Command(BaseCommand):
    help = 'Setup lab6 with default data'
    
    def handle(self, *args, **options):
        # Создаем защищенные ресурсы
        resources = [
            {'name': 'Вход в систему', 'description': 'Страница аутентификации пользователей', 'resource_type': 'admin', 'url_name': 'login'},
            {'name': 'Регистрация', 'description': 'Страница регистрации новых пользователей', 'resource_type': 'admin', 'url_name': 'register'},
            {'name': 'Панель управления', 'description': 'Основная панель пользователя', 'resource_type': 'admin', 'url_name': 'dashboard'},
            {'name': 'Профиль пользователя', 'description': 'Редактирование профиля', 'resource_type': 'admin', 'url_name': 'profile'},
            {'name': 'Панель студента', 'description': 'Защищенная зона для студентов', 'resource_type': 'student', 'url_name': 'student_dashboard'},
            {'name': 'Панель преподавателя', 'description': 'Защищенная зона для преподавателей', 'resource_type': 'teacher', 'url_name': 'teacher_dashboard'},
            {'name': 'Панель администратора', 'description': 'Защищенная зона для администраторов', 'resource_type': 'admin', 'url_name': 'admin_dashboard'},
        ]
        
        for resource_data in resources:
            resource, created = ProtectedResource.objects.get_or_create(
                url_name=resource_data['url_name'],
                defaults=resource_data
            )
            if created:
                self.stdout.write(f'✅ Создан ресурс: {resource.name}')
        
        self.stdout.write(self.style.SUCCESS('🎉 Лабораторная работа №6 настроена!'))