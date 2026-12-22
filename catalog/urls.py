from django.urls import path
from . import views

urlpatterns = [
    path('materials/', views.material_list, name='material_list'),
    path('materials/create/', views.material_create, name='material_create'),
    path('materials/<int:pk>/edit/', views.material_edit, name='material_edit'),
    path(
        'materials/<int:pk>/suppliers/add/',
        views.material_supplier_add,
        name='material_supplier_add',
    ),
    path(
        'materials/<int:pk>/suppliers/<int:supplier_id>/remove/',
        views.material_supplier_remove,
        name='material_supplier_remove',
    ),
]
