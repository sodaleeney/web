from django.urls import path
from . import views

app_name = 'lab5'

urlpatterns = [
    # Главная страница
    path('', views.lab5_home, name='lab5_home'),
    
    # Студенты
    path('students/', views.student_list, name='student_list'),
    path('students/add/', views.add_student, name='add_student'),
    path('students/<int:student_id>/', views.student_detail, name='student_detail'),
    
    # Курсы
    path('courses/', views.course_list, name='course_list'),
    path('courses/add/', views.add_course, name='add_course'),
    path('courses/<int:course_id>/', views.course_detail, name='course_detail'),
    
    # Записи на курсы
    path('enrollments/', views.enrollment_list, name='enrollment_list'),
    path('enrollments/add/', views.add_enrollment, name='add_enrollment'),
    
    # Демонстрация JSP-подобных возможностей
    path('jsp-demo/', views.jsp_demo, name='jsp_demo'),
]