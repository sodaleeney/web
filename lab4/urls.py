from django.urls import path
from . import views

app_name = 'lab4'

urlpatterns = [
    path('', views.lab4_home, name='lab4_home'),
    path('books/', views.book_list, name='book_list'),
    path('books/add/', views.add_book, name='add_book'),
    path('profile/', views.reader_profile, name='reader_profile'),
    path('demo/', views.international_demo, name='international_demo'),
    path('set-language/', views.set_language, name='set_language'),
]