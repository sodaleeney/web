from django import forms
from .models import Book, Reader

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author', 'is_read']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите название книги'
            }),
            'author': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Введите автора'
            }),
            'is_read': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }
        labels = {
            'title': 'Название книги',
            'author': 'Автор',
            'is_read': 'Прочитана'
        }

class ReaderForm(forms.ModelForm):
    class Meta:
        model = Reader
        fields = ['name', 'email']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите ваше имя'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите ваш email'
            })
        }
        labels = {
            'name': 'Имя читателя',
            'email': 'Email адрес'
        }

class SimpleReaderForm(forms.Form):
    """Простая форма без модели (аналог параметров сервлета)"""
    name = forms.CharField(
        max_length=100,
        label="Имя читателя",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите ваше имя'
        })
    )