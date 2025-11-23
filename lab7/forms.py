from django import forms
from .models import UserPreferences, CartItem, Message

class UserPreferencesForm(forms.ModelForm):
    """Форма настроек пользователя"""
    class Meta:
        model = UserPreferences
        fields = ['theme', 'language', 'notifications_enabled', 'items_per_page']
        widgets = {
            'theme': forms.Select(attrs={
                'class': 'form-control',
                'onchange': 'this.form.submit()'
            }),
            'language': forms.Select(attrs={
                'class': 'form-control', 
                'onchange': 'this.form.submit()'
            }),
            'notifications_enabled': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'onchange': 'this.form.submit()'
            }),
            'items_per_page': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '5',
                'max': '50'
            }),
        }

class AddToCartForm(forms.ModelForm):
    """Форма добавления товара в корзину"""
    product_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Название товара'
        })
    )
    price = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Цена',
            'step': '0.01'
        })
    )
    quantity = forms.IntegerField(
        min_value=1,
        initial=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Количество'
        })
    )

    class Meta:
        model = CartItem
        fields = ['product_name', 'price', 'quantity']

class MessageForm(forms.ModelForm):
    """Форма отправки сообщения"""
    content = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Введите ваше сообщение...',
            'rows': 3
        })
    )

    class Meta:
        model = Message
        fields = ['message_type', 'content']
        widgets = {
            'message_type': forms.Select(attrs={
                'class': 'form-control'
            }),
        }

class CookiePreferencesForm(forms.Form):
    """Форма настроек cookies"""
    theme = forms.ChoiceField(
        choices=UserPreferences.THEME_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control',
            'onchange': 'saveCookiePreferences()'
        })
    )
    language = forms.ChoiceField(
        choices=UserPreferences.LANGUAGE_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control',
            'onchange': 'saveCookiePreferences()'
        })
    )
    accept_cookies = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'onchange': 'saveCookiePreferences()'
        })
    )

class SessionDataForm(forms.Form):
    """Форма для работы с данными сессии"""
    key = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ключ'
        })
    )
    value = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Значение'
        })
    )