import pytest
from django.core.exceptions import ValidationError

from catalog.forms import MaterialForm
from catalog.models import Material


def clean_field(field_name, value):
    return MaterialForm().fields[field_name].clean(value)


def test_material_name_is_required():
    with pytest.raises(ValidationError):
        clean_field('material_name', '')


def test_material_name_is_unique_in_model():
    assert Material._meta.get_field('material_name').unique is True


@pytest.mark.parametrize('field_name', ['price', 'store_quantity'])
def test_price_and_store_quantity_cannot_be_negative(field_name):
    with pytest.raises(ValidationError):
        clean_field(field_name, '-1')


def test_quantity_per_package_must_be_positive():
    with pytest.raises(ValidationError):
        clean_field('quantity_per_package', '0')

    with pytest.raises(ValidationError):
        clean_field('quantity_per_package', '-1')


def test_unit_field_has_select_choices():
    unit_field = MaterialForm().fields['unit']

    assert unit_field.choices is not None
    assert ('кг', 'Килограммы (кг)') in unit_field.choices
