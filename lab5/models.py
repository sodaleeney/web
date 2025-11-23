from django.db import models

class Student(models.Model):
    name = models.CharField(max_length=100, verbose_name="Имя студента")
    group = models.CharField(max_length=50, verbose_name="Группа")
    email = models.EmailField(verbose_name="Email")
    registration_date = models.DateTimeField(auto_now_add=True, verbose_name="Дата регистрации")

    def __str__(self):
        return f"{self.name} ({self.group})"

    class Meta:
        verbose_name = "Студент"
        verbose_name_plural = "Студенты"

class Course(models.Model):
    title = models.CharField(max_length=200, verbose_name="Название курса")
    description = models.TextField(verbose_name="Описание курса")
    credits = models.IntegerField(verbose_name="Кредиты")
    is_active = models.BooleanField(default=True, verbose_name="Активный курс")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Курс"
        verbose_name_plural = "Курсы"

class Enrollment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, verbose_name="Студент")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name="Курс")
    enrollment_date = models.DateTimeField(auto_now_add=True, verbose_name="Дата записи")
    grade = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True, verbose_name="Оценка")

    def __str__(self):
        return f"{self.student.name} - {self.course.title}"

    class Meta:
        verbose_name = "Запись на курс"
        verbose_name_plural = "Записи на курсы"
        unique_together = ['student', 'course']