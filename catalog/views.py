import math
from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.db.models import Prefetch, Q
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from .forms import MaterialForm, SupplierForm
from .models import Material, MaterialSupplier, MaterialType, Supplier


def home(request):
    return render(request, 'home.html')


def calculate_minimum_purchase(
    minimum_quantity,
    stock_quantity,
    quantity_per_package,
    price,
):
    """Calculate the minimum purchase needed to restore the stock level."""
    result = {
        'is_valid': False,
        'needs_purchase': False,
        'shortage': 0,
        'packages': 0,
        'purchase_quantity': 0,
        'purchase_cost': Decimal('0.00'),
        'error': '',
    }

    try:
        minimum_quantity = Decimal(str(minimum_quantity))
        stock_quantity = Decimal(str(stock_quantity))
    except (InvalidOperation, TypeError, ValueError):
        result['error'] = 'Недостаточно данных для расчёта.'
        return result

    if minimum_quantity < 0 or stock_quantity < 0:
        result['error'] = 'Минимальное количество и остаток не могут быть отрицательными.'
        return result

    shortage = max(minimum_quantity - stock_quantity, Decimal('0'))
    result['shortage'] = shortage

    if shortage == 0:
        result['is_valid'] = True
        return result

    try:
        quantity_per_package = Decimal(str(quantity_per_package))
        price = Decimal(str(price))
    except (InvalidOperation, TypeError, ValueError):
        result['error'] = 'Укажите количество в упаковке и цену для расчёта.'
        return result

    if quantity_per_package <= 0 or price < 0:
        result['error'] = 'Количество в упаковке должно быть больше нуля, а цена — неотрицательной.'
        return result

    packages = math.ceil(shortage / quantity_per_package)
    purchase_quantity = packages * quantity_per_package

    result.update(
        {
            'is_valid': True,
            'needs_purchase': True,
            'packages': packages,
            'purchase_quantity': purchase_quantity,
            'purchase_cost': purchase_quantity * price,
        }
    )
    return result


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
    purchase_calculation = calculate_minimum_purchase(
        material.minimal_quantity,
        material.store_quantity,
        material.quantity_per_package,
        material.price,
    )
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
            'purchase_calculation': purchase_calculation,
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


def material_delete(request, pk):
    material = get_object_or_404(Material, pk=pk)

    if request.method == 'POST':
        with transaction.atomic():
            MaterialSupplier.objects.filter(material=material).delete()
            material.delete()
        return redirect('material_list')

    return render(request, 'material_confirm_delete.html', {'material': material})


def supplier_list(request):
    supplier_search = request.GET.get('supplier_search', '').strip()
    suppliers = Supplier.objects.all()

    if supplier_search:
        suppliers = suppliers.filter(supplier_name__icontains=supplier_search)

    suppliers = suppliers.order_by('supplier_name')
    return render(
        request,
        'supplier_list.html',
        {
            'suppliers': suppliers,
            'supplier_search': supplier_search,
        },
    )


def supplier_create(request):
    if request.method == 'POST':
        form = SupplierForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('supplier_list')
    else:
        form = SupplierForm()

    return render(request, 'supplier_form.html', {'form': form})


def supplier_edit(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)

    if request.method == 'POST':
        form = SupplierForm(request.POST, instance=supplier)
        if form.is_valid():
            form.save()
            return redirect('supplier_list')
    else:
        form = SupplierForm(instance=supplier)

    return render(
        request,
        'supplier_form.html',
        {'form': form, 'supplier': supplier},
    )


def supplier_delete(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)

    if request.method == 'POST':
        with transaction.atomic():
            MaterialSupplier.objects.filter(supplier=supplier).delete()
            supplier.delete()
        return redirect('supplier_list')

    return render(request, 'supplier_confirm_delete.html', {'supplier': supplier})
