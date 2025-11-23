from django.db import models
from django.utils.translation import gettext_lazy as _

class InternationalBook(models.Model):
    title = models.CharField(max_length=200, verbose_name=_("Название книги"))
    author = models.CharField(max_length=100, verbose_name=_("Автор"))
    description = models.TextField(verbose_name=_("Описание"), blank=True)
    is_read = models.BooleanField(default=False, verbose_name=_("Прочитана"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Дата добавления"))

    def __str__(self):
        return f"{self.title} - {self.author}"

    class Meta:
        verbose_name = _("Книга")
        verbose_name_plural = _("Книги")

class Reader(models.Model):
    name = models.CharField(max_length=100, verbose_name=_("Имя читателя"))
    country = models.CharField(max_length=100, verbose_name=_("Страна"))
    language = models.CharField(
        max_length=10, 
        choices=[('ru', 'Russian'), ('en', 'English')],
        default='ru',
        verbose_name=_("Предпочитаемый язык")
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = _("Читатель")
        verbose_name_plural = _("Читатели")