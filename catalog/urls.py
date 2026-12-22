from django.urls import path
from . import views

urlpatterns = [
    path('materials/', views.material_list, name='material_list'),
    path('materials/create/', views.material_create, name='material_create'),
]
