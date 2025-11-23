from django.contrib import admin
from .models import Student, Course, Enrollment

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['name', 'group', 'email', 'registration_date']
    list_filter = ['group', 'registration_date']
    search_fields = ['name', 'group', 'email']
    date_hierarchy = 'registration_date'

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'credits', 'is_active', 'created_at']
    list_filter = ['is_active', 'credits', 'created_at']
    search_fields = ['title', 'description']
    list_editable = ['is_active']
    date_hierarchy = 'created_at'

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'enrollment_date', 'grade']
    list_filter = ['enrollment_date', 'course', 'grade']
    search_fields = ['student__name', 'course__title']
    date_hierarchy = 'enrollment_date'
    autocomplete_fields = ['student', 'course']