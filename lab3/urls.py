from django.urls import path
from . import views

app_name = 'lab3'

urlpatterns = [
    path('', views.lab3_home, name='lab3_home'),
    path('books/', views.book_list, name='book_list'),
    path('books/add/', views.add_book, name='add_book'),
    path('reader/', views.reader_info, name='reader_info'),
    path('process/', views.process_reader, name='process_reader'),
    path('books/session/', views.book_list_session, name='book_list_session'),
    path('clear-session/', views.clear_session, name='clear_session'),
]