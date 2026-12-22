from decimal import Decimal

import pytest

from catalog.views import calculate_minimum_purchase


def test_calculate_minimum_purchase_from_example():
    result = calculate_minimum_purchase(100, 65, 20, 15)

    assert result['is_valid'] is True
    assert result['needs_purchase'] is True
    assert result['shortage'] == Decimal('35')
    assert result['packages'] == 2
    assert result['purchase_quantity'] == Decimal('40')
    assert result['purchase_cost'] == Decimal('600')


@pytest.mark.parametrize(
    ('minimum_quantity', 'stock_quantity', 'quantity_per_package', 'price', 'packages'),
    [
        (100, 0, 30, 12, 4),
        (100, 99, 20, Decimal('15.50'), 1),
        (100, 100, 20, 15, 0),
        (100, 125, 20, 15, 0),
    ],
)
def test_calculate_minimum_purchase_rounds_up_and_handles_sufficient_stock(
    minimum_quantity,
    stock_quantity,
    quantity_per_package,
    price,
    packages,
):
    result = calculate_minimum_purchase(
        minimum_quantity,
        stock_quantity,
        quantity_per_package,
        price,
    )

    assert result['is_valid'] is True
    assert result['packages'] == packages

    if packages == 0:
        assert result['needs_purchase'] is False
        assert result['purchase_quantity'] == 0
        assert result['purchase_cost'] == Decimal('0.00')
    else:
        assert result['needs_purchase'] is True
        assert result['purchase_quantity'] == packages * Decimal(str(quantity_per_package))


@pytest.mark.parametrize(
    ('minimum_quantity', 'stock_quantity', 'quantity_per_package', 'price'),
    [
        (None, 10, 5, 10),
        (100, None, 5, 10),
        (100, 10, None, 10),
        (100, 10, 0, 10),
        (100, 10, 5, -1),
        ('invalid', 10, 5, 10),
    ],
)
def test_calculate_minimum_purchase_handles_invalid_values(
    minimum_quantity,
    stock_quantity,
    quantity_per_package,
    price,
):
    result = calculate_minimum_purchase(
        minimum_quantity,
        stock_quantity,
        quantity_per_package,
        price,
    )

    assert result['is_valid'] is False
    assert result['error']
