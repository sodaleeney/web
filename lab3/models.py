from django.db import models

class Book(models.Model):
    title = models.CharField(max_length=200, verbose_name="Название книги")
    author = models.CharField(max_length=100, verbose_name="Автор")
    is_read = models.BooleanField(default=False, verbose_name="Прочитана")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата добавления")

    def __str__(self):
        return f"{self.title} - {self.author}"

    class Meta:
        verbose_name = "Книга"
        verbose_name_plural = "Книги"

class Reader(models.Model):
    name = models.CharField(max_length=100, verbose_name="Имя читателя")
    email = models.EmailField(verbose_name="Email")
    registration_date = models.DateTimeField(auto_now_add=True, verbose_name="Дата регистрации")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Читатель"
        verbose_name_plural = "Читатели"