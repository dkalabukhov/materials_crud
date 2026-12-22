from django.db import models


class MaterialType(models.Model):
    id = models.AutoField(primary_key=True)
    material_type = models.CharField(
        unique=True,
        max_length=255,
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = 'material_types'

    def __str__(self):
        return self.material_type or ''


class Material(models.Model):
    id = models.AutoField(primary_key=True)
    description = models.TextField(blank=True, null=True)
    material_name = models.CharField(
        unique=True,
        max_length=255,
        blank=True,
        null=True
    )
    material_type = models.ForeignKey(
        MaterialType,
        models.DO_NOTHING,
        db_column='material_type',
        blank=True,
        null=True
    )
    material_picture = models.TextField(blank=True, null=True)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )
    store_quantity = models.IntegerField(blank=True, null=True)
    minimal_quantity = models.IntegerField(blank=True, null=True)
    quantity_per_package = models.IntegerField(blank=True, null=True)
    unit = models.CharField(max_length=10, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'materials'


class Supplier(models.Model):
    id = models.AutoField(primary_key=True)
    supplier_name = models.CharField(
        unique=True,
        max_length=255,
        blank=True,
        null=True
    )
    supplier_type = models.CharField(max_length=10, blank=True, null=True)
    inn = models.CharField(max_length=12, unique=True, blank=True, null=True)
    rating = models.IntegerField(blank=True, null=True)
    working_date = models.DateField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'suppliers'


class MaterialSupplier(models.Model):
    pk = models.CompositePrimaryKey('material_id', 'supplier_id')
    material = models.ForeignKey(Material, models.DO_NOTHING)
    supplier = models.ForeignKey(Supplier, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'materials_suppliers'
