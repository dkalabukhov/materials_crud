from django import forms

from .models import Material, Supplier


UNIT_CHOICES = (
    ('', 'Выберите единицу измерения'),
    ('кг', 'Килограммы (кг)'),
    ('г', 'Граммы (г)'),
    ('л', 'Литры (л)'),
    ('м', 'Метры (м)'),
    ('см', 'Сантиметры (см)'),
    ('шт', 'Штуки (шт)'),
    ('упак.', 'Упаковки (упак.)'),
)


class MaterialForm(forms.ModelForm):
    material_name = forms.CharField(
        label='Название материала',
        max_length=255,
        required=True,
    )
    price = forms.DecimalField(
        label='Цена',
        max_digits=10,
        decimal_places=2,
        min_value=0,
        required=False,
    )
    minimal_quantity = forms.IntegerField(
        label='Минимальное количество',
        min_value=0,
        required=False,
    )
    store_quantity = forms.IntegerField(
        label='Количество на складе',
        min_value=0,
        required=False,
    )
    quantity_per_package = forms.IntegerField(
        label='Количество в упаковке',
        min_value=1,
        required=False,
    )
    unit = forms.ChoiceField(
        label='Единица измерения',
        choices=UNIT_CHOICES,
        required=False,
    )

    class Meta:
        model = Material
        fields = [
            'material_name',
            'description',
            'material_type',
            'material_picture',
            'price',
            'store_quantity',
            'minimal_quantity',
            'quantity_per_package',
            'unit',
        ]
        labels = {
            'material_name': 'Название материала',
            'description': 'Описание',
            'material_type': 'Тип материала',
            'material_picture': 'Изображение материала',
            'store_quantity': 'Количество на складе',
            'quantity_per_package': 'Количество в упаковке',
            'unit': 'Единица измерения',
        }
        widgets = {
            'description': forms.Textarea(),
        }


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = [
            'supplier_name',
            'supplier_type',
            'inn',
            'rating',
            'working_date',
        ]
        labels = {
            'supplier_name': 'Название поставщика',
            'supplier_type': 'Тип поставщика',
            'inn': 'ИНН',
            'rating': 'Рейтинг',
            'working_date': 'Дата начала сотрудничества',
        }
        widgets = {
            'working_date': forms.DateInput(attrs={'type': 'date'}),
        }
