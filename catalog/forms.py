from django import forms

from .models import Material


class MaterialForm(forms.ModelForm):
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
