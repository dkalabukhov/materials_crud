from django.db.models import Q
from django.shortcuts import render
from .models import Material, MaterialType


def material_list(request):
    sort = request.GET.get('sort', 'material_name')
    selected_type = request.GET.get('type', '')
    search_query = request.GET.get('search', '').strip()

    sort_options = {
        'material_name': 'material_name',
        '-material_name': '-material_name',
        'store_quantity': 'store_quantity',
        '-store_quantity': '-store_quantity',
        'price': 'price',
        '-price': '-price',
    }

    materials = Material.objects.all()

    if selected_type:
        materials = materials.filter(material_type_id=selected_type)

    if search_query:
        materials = materials.filter(
            Q(material_name__icontains=search_query)
            | Q(description__icontains=search_query)
        )

    order_by = sort_options.get(sort, 'material_name')
    materials = materials.order_by(order_by)

    material_types = MaterialType.objects.all()

    context = {
        'materials': materials,
        'material_types': material_types,
        'selected_type': selected_type,
        'selected_sort': sort,
        'search_query': search_query,
    }

    return render(request, 'material_list.html', context)
