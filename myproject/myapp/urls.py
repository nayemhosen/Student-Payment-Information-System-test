from django.urls import path
from . import views

app_name = 'public_viewer'

urlpatterns = [
    path('', views.student_search_page, name='search'),
    path('api/student/<str:roll>/', views.get_student_data, name='get_student'),
]
