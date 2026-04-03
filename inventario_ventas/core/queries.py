# core/queries.py

from __future__ import annotations

from django.db.models import (
    Sum,
    Count,
    F,
    Value,
    DecimalField,
    IntegerField,
    ExpressionWrapper,
)
from django.db.models.functions import Coalesce

from .models import Sale, Product


DECIMAL_OUT = DecimalField(max_digits=18, decimal_places=2)
INT_OUT = IntegerField()


def report_sales_by_product():
    # IMPORTANTE (Django 6): Coalesce + literales (0) puede mezclar tipos
    # Solución: Value(..., output_field=...) o output_field explícito en Coalesce.
    return (
        Sale.objects.values("product__sku", "product__name")
        .annotate(
            orders=Count("id"),
            units_sold=Coalesce(
                Sum("quantity"),
                Value(0, output_field=INT_OUT),
                output_field=INT_OUT,
            ),
            income=Coalesce(
                Sum("total"),
                Value(0, output_field=DECIMAL_OUT),
                output_field=DECIMAL_OUT,
            ),
        )
        .order_by("-income")
    )


def report_income_summary():
    return Sale.objects.aggregate(
        total_income=Coalesce(
            Sum("total"),
            Value(0, output_field=DECIMAL_OUT),
            output_field=DECIMAL_OUT,
        ),
        total_orders=Count("id"),
        total_units=Coalesce(
            Sum("quantity"),
            Value(0, output_field=INT_OUT),
            output_field=INT_OUT,
        ),
    )


def report_stock_valuation():
    # stock (int) * price (decimal) => decimal
    value_expr = ExpressionWrapper(
        F("stock") * F("price"),
        output_field=DECIMAL_OUT,
    )

    return Product.objects.filter(is_active=True).aggregate(
        inventory_value=Coalesce(
            Sum(value_expr),
            Value(0, output_field=DECIMAL_OUT),
            output_field=DECIMAL_OUT,
        )
    )