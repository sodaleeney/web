from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import reverse
from django.contrib import messages
from django.db.models import Q, Avg, Count
from .models import Student, Course, Enrollment
from .forms import StudentForm, CourseForm, EnrollmentForm, SearchForm

def lab5_home(request):
    """Главная страница лабораторной работы №5"""
    try:
        # Статистика для главной страницы с обработкой ошибок
        stats = {
            'total_students': Student.objects.count() if Student.objects.exists() else 0,
            'total_courses': Course.objects.count() if Course.objects.exists() else 0,
            'total_enrollments': Enrollment.objects.count() if Enrollment.objects.exists() else 0,
            'active_courses': Course.objects.filter(is_active=True).count() if Course.objects.exists() else 0,
        }
        
        # Последние записи с обработкой ошибок
        recent_enrollments = []
        if Enrollment.objects.exists():
            recent_enrollments = Enrollment.objects.select_related('student', 'course').order_by('-enrollment_date')[:5]
        
        context = {
            'stats': stats,
            'recent_enrollments': recent_enrollments,
        }
        
    except Exception as e:
        # Если есть ошибки в моделях или запросах
        context = {
            'stats': {
                'total_students': 0,
                'total_courses': 0, 
                'total_enrollments': 0,
                'active_courses': 0,
            },
            'recent_enrollments': [],
            'error': str(e)
        }
    
    return render(request, 'lab5_home.html', context)
def student_list(request):
    """Список студентов с поиском и фильтрацией"""
    students = Student.objects.all().order_by('name')
    search_form = SearchForm(request.GET or None)
    
    # Поиск студентов
    if search_form.is_valid() and search_form.cleaned_data['query']:
        query = search_form.cleaned_data['query']
        students = students.filter(
            Q(name__icontains=query) | Q(group__icontains=query)
        )
    
    context = {
        'students': students,
        'search_form': search_form,
        'search_query': request.GET.get('query', ''),
    }
    return render(request, 'student_list.html', context)

def student_detail(request, student_id):
    """Детальная информация о студенте"""
    student = get_object_or_404(Student, id=student_id)
    enrollments = Enrollment.objects.filter(student=student).select_related('course')
    
    # Статистика студента
    total_courses = enrollments.count()
    average_grade = enrollments.aggregate(avg_grade=Avg('grade'))['avg_grade']
    
    context = {
        'student': student,
        'enrollments': enrollments,
        'total_courses': total_courses,
        'average_grade': average_grade,
    }
    return render(request, 'student_detail.html', context)

def add_student(request):
    """Добавление нового студента"""
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save()
            messages.success(request, f'Студент {student.name} успешно добавлен!')
            return redirect('lab5:student_list')
    else:
        form = StudentForm()
    
    context = {'form': form}
    return render(request, 'add_student.html', context)

# ==================== КУРСЫ (аналог JSP страниц) ====================

def course_list(request):
    """Список курсов"""
    courses = Course.objects.all().order_by('title')
    
    # Статистика по курсам
    course_stats = []
    for course in courses:
        enroll_count = Enrollment.objects.filter(course=course).count()
        avg_grade = Enrollment.objects.filter(course=course).aggregate(avg=Avg('grade'))['avg']
        course_stats.append({
            'course': course,
            'enroll_count': enroll_count,
            'avg_grade': avg_grade,
        })
    
    context = {
        'course_stats': course_stats,
    }
    return render(request, 'course_list.html', context)

def course_detail(request, course_id):
    """Детальная информация о курсе"""
    course = get_object_or_404(Course, id=course_id)
    enrollments = Enrollment.objects.filter(course=course).select_related('student')
    
    # Статистика курса
    total_students = enrollments.count()
    average_grade = enrollments.aggregate(avg_grade=Avg('grade'))['avg_grade']
    grade_distribution = enrollments.exclude(grade__isnull=True).values('grade').annotate(count=Count('id'))
    
    context = {
        'course': course,
        'enrollments': enrollments,
        'total_students': total_students,
        'average_grade': average_grade,
        'grade_distribution': grade_distribution,
    }
    return render(request, 'course_detail.html', context)

def add_course(request):
    """Добавление нового курса"""
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save()
            messages.success(request, f'Курс "{course.title}" успешно добавлен!')
            return redirect('lab5:course_list')
    else:
        form = CourseForm()
    
    context = {'form': form}
    return render(request, 'add_course.html', context)

# ==================== ЗАПИСИ НА КУРСЫ (аналог JSP страниц) ====================

def enrollment_list(request):
    """Список всех записей на курсы"""
    enrollments = Enrollment.objects.select_related('student', 'course').all().order_by('-enrollment_date')
    
    context = {
        'enrollments': enrollments,
    }
    return render(request, 'enrollment_list.html', context)

def add_enrollment(request):
    """Запись студента на курс"""
    if request.method == 'POST':
        form = EnrollmentForm(request.POST)
        if form.is_valid():
            enrollment = form.save()
            messages.success(request, f'Студент {enrollment.student.name} записан на курс "{enrollment.course.title}"!')
            return redirect('lab5:enrollment_list')
    else:
        form = EnrollmentForm()
    
    context = {'form': form}
    return render(request, 'add_enrollment.html', context)

# ==================== ОБРАБОТКА ОШИБОК (аналог JSP error pages) ====================

def custom_404(request, exception=None):
    """Кастомная страница 404 ошибки"""
    return render(request, 'errors/404.html', status=404)

def custom_500(request):
    """Кастомная страница 500 ошибки"""
    return render(request, 'errors/500.html', status=500)

# ==================== ДЕМОНСТРАЦИЯ JSP-ПОДОБНЫХ ВОЗМОЖНОСТЕЙ ====================

def jsp_demo(request):
    """Демонстрация JSP-подобных возможностей в Django Templates"""
    
    # Пример данных для демонстрации
    students = Student.objects.all()[:5]
    courses = Course.objects.filter(is_active=True)[:3]
    
    # Переменные для демонстрации различных возможностей
    demo_variables = {
        'current_user': 'Иванов И.И.',
        'page_views': 1425,
        'server_time': '2024-01-07 19:30:00',
    }
    
    # Пример коллекции для итерации
    programming_languages = ['Python', 'Java', 'JavaScript', 'C++', 'C#']
    
    # Условные данные
    user_role = 'admin'
    is_logged_in = True
    
    context = {
        'students': students,
        'courses': courses,
        'demo_variables': demo_variables,
        'programming_languages': programming_languages,
        'user_role': user_role,
        'is_logged_in': is_logged_in,
    }
    return render(request, 'jsp_demo.html', context)