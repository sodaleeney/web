from django import forms
from django.utils.translation import gettext_lazy as _
from .models import InternationalBook, Reader

class InternationalBookForm(forms.ModelForm):
    class Meta:
        model = InternationalBook
        fields = ['title', 'author', 'description', 'is_read']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('Введите название книги')
            }),
            'author': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('Введите автора')
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': _('Введите описание книги'),
                'rows': 3
            }),
            'is_read': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }
        labels = {
            'title': _('Название книги'),
            'author': _('Автор'),
            'description': _('Описание'),
            'is_read': _('Прочитана')
        }

class ReaderForm(forms.ModelForm):
    class Meta:
        model = Reader
        fields = ['name', 'country', 'language']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('Введите ваше имя')
            }),
            'country': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': _('Введите вашу страну')
            }),
            'language': forms.Select(attrs={
                'class': 'form-control'
            })
        }
        labels = {
            'name': _('Имя читателя'),
            'country': _('Страна'),
            'language': _('Предпочитаемый язык')
        }

class LanguageForm(forms.Form):
    """Форма для выбора языка"""
    language = forms.ChoiceField(
        choices=[('ru', 'Русский'), ('en', 'English')],
        label=_("Выберите язык"),
        widget=forms.Select(attrs={'class': 'form-control', 'onchange': 'this.form.submit()'})
    )