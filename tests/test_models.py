from django.db import models

from catalog.models import Material, MaterialSupplier, MaterialType, Supplier


def test_material_type_string_representation_uses_russian_name():
    material_type = MaterialType(material_type='Краски')

    assert str(material_type) == 'Краски'


def test_empty_material_type_has_safe_string_representation():
    material_type = MaterialType(material_type=None)

    assert str(material_type) == ''


def test_material_has_expected_fields_and_database_table():
    material_field_names = {
        field.name for field in Material._meta.get_fields()
    }

    assert {
        'description',
        'material_name',
        'material_type',
        'material_picture',
        'price',
        'store_quantity',
        'minimal_quantity',
        'quantity_per_package',
        'unit',
    } <= material_field_names
    assert Material._meta.db_table == 'materials'
    assert Material._meta.managed is False


def test_material_name_is_unique_and_material_type_is_foreign_key():
    material_name = Material._meta.get_field('material_name')
    material_type = Material._meta.get_field('material_type')

    assert material_name.unique is True
    assert isinstance(material_type, models.ForeignKey)
    assert material_type.remote_field.model is MaterialType


def test_supplier_has_unique_name_and_inn():
    supplier_name = Supplier._meta.get_field('supplier_name')
    inn = Supplier._meta.get_field('inn')

    assert supplier_name.unique is True
    assert inn.unique is True
    assert Supplier._meta.db_table == 'suppliers'
    assert Supplier._meta.managed is False


def test_material_supplier_links_material_and_supplier():
    material = MaterialSupplier._meta.get_field('material')
    supplier = MaterialSupplier._meta.get_field('supplier')

    assert isinstance(material, models.ForeignKey)
    assert isinstance(supplier, models.ForeignKey)
    assert material.remote_field.model is Material
    assert supplier.remote_field.model is Supplier
    assert MaterialSupplier._meta.db_table == 'materials_suppliers'
    assert MaterialSupplier._meta.pk.field_names == ('material_id', 'supplier_id')
