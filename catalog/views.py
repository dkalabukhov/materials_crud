from django.db.models import Prefetch, Q
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from .forms import MaterialForm
from .models import Material, MaterialSupplier, MaterialType, Supplier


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

    materials = Material.objects.prefetch_related(
        Prefetch(
            'materialsupplier_set',
            queryset=MaterialSupplier.objects.select_related('supplier'),
            to_attr='supplier_links',
        )
    )

    if selected_type:
        materials = materials.filter(material_type_id=selected_type)

    if search_query:
        materials = materials.filter(
            Q(material_name__icontains=search_query)
            | Q(description__icontains=search_query)
        )

    order_by = sort_options.get(sort, 'material_name')
    materials = materials.order_by(order_by)

    paginator = Paginator(materials, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    material_types = MaterialType.objects.all()

    context = {
        'materials': page_obj,
        'page_obj': page_obj,
        'material_types': material_types,
        'selected_type': selected_type,
        'selected_sort': sort,
        'search_query': search_query,
    }

    return render(request, 'material_list.html', context)


def material_create(request):
    if request.method == 'POST':
        form = MaterialForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('material_list')
    else:
        form = MaterialForm()

    return render(request, 'material_form.html', {'form': form})


def material_edit(request, pk):
    material = get_object_or_404(Material, pk=pk)
    supplier_search = request.GET.get('supplier_search', '').strip()
    material_suppliers = (
        MaterialSupplier.objects
        .filter(material=material)
        .select_related('supplier')
        .order_by('supplier__supplier_name')
    )
    linked_supplier_ids = material_suppliers.values_list('supplier_id', flat=True)
    available_suppliers = Supplier.objects.exclude(id__in=linked_supplier_ids)

    if supplier_search:
        available_suppliers = available_suppliers.filter(
            supplier_name__icontains=supplier_search
        )
    available_suppliers = available_suppliers.order_by('supplier_name')

    if request.method == 'POST':
        form = MaterialForm(request.POST, instance=material)
        if form.is_valid():
            form.save()
            return redirect('material_list')
    else:
        form = MaterialForm(instance=material)

    return render(
        request,
        'material_form.html',
        {
            'form': form,
            'material': material,
            'material_suppliers': material_suppliers,
            'available_suppliers': available_suppliers,
            'supplier_search': supplier_search,
        },
    )


def material_supplier_add(request, pk):
    material = get_object_or_404(Material, pk=pk)

    if request.method == 'POST':
        supplier = get_object_or_404(
            Supplier,
            pk=request.POST.get('supplier_id'),
        )
        MaterialSupplier.objects.get_or_create(
            material=material,
            supplier=supplier,
        )

    return redirect('material_edit', pk=material.pk)


def material_supplier_remove(request, pk, supplier_id):
    material = get_object_or_404(Material, pk=pk)

    if request.method == 'POST':
        MaterialSupplier.objects.filter(
            material=material,
            supplier_id=supplier_id,
        ).delete()

    return redirect('material_edit', pk=material.pk)
