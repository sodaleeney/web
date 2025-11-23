from django.core.management.base import BaseCommand
from lab5.models import Student, Course, Enrollment

class Command(BaseCommand):
    help = 'Load sample data for lab5'
    
    def handle(self, *args, **options):
        # Очищаем существующие данные
        Enrollment.objects.all().delete()
        Student.objects.all().delete()
        Course.objects.all().delete()
        
        # Создаем студентов
        students_data = [
            {'name': 'Иванов Иван Иванович', 'group': 'ИС-21', 'email': 'ivanov@edu.ru'},
            {'name': 'Петрова Анна Сергеевна', 'group': 'ПИ-22', 'email': 'petrova@edu.ru'},
            {'name': 'Сидоров Алексей Петрович', 'group': 'ИС-21', 'email': 'sidorov@edu.ru'},
            {'name': 'Козлова Мария Владимировна', 'group': 'ПИ-22', 'email': 'kozlova@edu.ru'},
            {'name': 'Николаев Дмитрий Олегович', 'group': 'ИС-23', 'email': 'nikolaev@edu.ru'},
        ]
        
        students = []
        for data in students_data:
            student = Student.objects.create(**data)
            students.append(student)
            self.stdout.write(f'✅ Создан студент: {student.name}')
        
        # Создаем курсы
        courses_data = [
            {'title': 'Web-программирование', 'description': 'Изучение современных технологий web-разработки', 'credits': 5, 'is_active': True},
            {'title': 'Базы данных', 'description': 'Проектирование и работа с базами данных', 'credits': 4, 'is_active': True},
            {'title': 'Объектно-ориентированное программирование', 'description': 'Основы ООП и паттерны проектирования', 'credits': 6, 'is_active': True},
            {'title': 'Математический анализ', 'description': 'Дифференциальное и интегральное исчисление', 'credits': 5, 'is_active': False},
        ]
        
        courses = []
        for data in courses_data:
            course = Course.objects.create(**data)
            courses.append(course)
            self.stdout.write(f'✅ Создан курс: {course.title}')
        
        # Создаем записи на курсы
        enrollments_data = [
            {'student': students[0], 'course': courses[0], 'grade': 8.5},
            {'student': students[0], 'course': courses[1], 'grade': 9.0},
            {'student': students[1], 'course': courses[0], 'grade': 7.5},
            {'student': students[1], 'course': courses[2], 'grade': 8.0},
            {'student': students[2], 'course': courses[1], 'grade': 6.5},
            {'student': students[3], 'course': courses[0], 'grade': 9.5},
            {'student': students[3], 'course': courses[1], 'grade': 8.0},
            {'student': students[3], 'course': courses[2], 'grade': 7.0},
            {'student': students[4], 'course': courses[0]},  # без оценки
        ]
        
        for data in enrollments_data:
            enrollment = Enrollment.objects.create(
                student=data['student'],
                course=data['course'],
                grade=data.get('grade')
            )
            self.stdout.write(f'✅ Создана запись: {enrollment.student.name} - {enrollment.course.title}')
        
        self.stdout.write(self.style.SUCCESS('🎉 Тестовые данные успешно загружены!'))
        self.stdout.write(f'📊 Итоги: {Student.objects.count()} студентов, {Course.objects.count()} курсов, {Enrollment.objects.count()} записей')