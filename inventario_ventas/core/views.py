from __future__ import annotations

from decimal import Decimal
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db import transaction

from .models import Category, Product, InventoryMovement, Sale
from .queries import (
    report_sales_by_product,
    report_income_summary,
    report_stock_valuation,
)
from .raw_sql import raw_sql_sales_by_category

# ============================================================
# VISTAS EDUCATIVAS (sin templates)
# Enfocadas en:
# - ORM CRUD
# - Migraciones (cambios de schema en models)
# - Consultas complejas / agregaciones
# - SQL raw con cursor
# ============================================================

@require_http_methods(["POST", "GET", "PUT", "DELETE"])
def orm_crud_demo(request):
    """
    Endpoint educativo para demostrar:
    - CREATE (objects.create)
    - READ (filter / get / select_related)
    - UPDATE (save / update_fields / queryset.update)
    - DELETE (delete)
    - Transacciones (transaction.atomic)
    """

    # Para simplificar enseñanza, usamos query params:
    # ?action=create_category&name=...
    # ?action=create_product&category=...&sku=...&name=...&price=...&stock=...
    # ?action=list_products
    # ?action=update_stock&sku=...&delta=...
    # ?action=delete_product&sku=...

    action = request.GET.get("action", "")

    if action == "create_category":
        name = (request.GET.get("name") or "").strip()
        obj = Category.objects.create(name=name)
        return JsonResponse({"created": True, "category": {"id": obj.id, "name": obj.name}})

    if action == "create_product":
        category_name = (request.GET.get("category") or "").strip()
        sku = (request.GET.get("sku") or "").strip()
        name = (request.GET.get("name") or "").strip()
        price = Decimal(request.GET.get("price") or "0")
        stock = int(request.GET.get("stock") or "0")

        category, _ = Category.objects.get_or_create(name=category_name)
        product = Product.objects.create(
            category=category,
            sku=sku,
            name=name,
            price=price,
            stock=stock,
        )
        return JsonResponse({"created": True, "product_id": product.id})

    if action == "list_products":
        # select_related evita N+1 al traer category en la misma query (JOIN)
        qs = Product.objects.select_related("category").order_by("id")
        data = [
            {
                "id": p.id,
                "sku": p.sku,
                "name": p.name,
                "category": p.category.name,
                "price": str(p.price),
                "stock": p.stock,
                "is_active": p.is_active,
            }
            for p in qs
        ]
        return JsonResponse({"items": data})

    if action == "update_stock":
        sku = (request.GET.get("sku") or "").strip()
        delta = int(request.GET.get("delta") or "0")

        # Transacción para consistencia: movimiento + stock
        with transaction.atomic():
            product = Product.objects.select_for_update().get(sku=sku)

            # registrar movimiento
            movement_type = InventoryMovement.IN if delta > 0 else InventoryMovement.OUT
            InventoryMovement.objects.create(
                product=product,
                movement_type=movement_type,
                quantity=abs(delta),
            )

            # update del stock
            product.stock = product.stock + delta
            product.save(update_fields=["stock"])

        return JsonResponse({"updated": True, "sku": sku, "new_stock": product.stock})

    if action == "delete_product":
        sku = (request.GET.get("sku") or "").strip()
        deleted, _ = Product.objects.filter(sku=sku).delete()
        return JsonResponse({"deleted": deleted})

    return JsonResponse(
        {
            "error": "use action param",
            "actions": [
                "create_category",
                "create_product",
                "list_products",
                "update_stock",
                "delete_product",
            ],
        },
        status=400,
    )


@require_http_methods(["GET"])
def orm_reports_demo(request):
    """
    Reportes con ORM:
    - values + annotate (GROUP BY)
    - Sum / Count / Avg
    - F expressions (operaciones en DB)
    - order_by y filtros
    """
    return JsonResponse(
        {
            "sales_by_product": list(report_sales_by_product()),
            "income_summary": report_income_summary(),
            "stock_valuation": report_stock_valuation(),
        }
    )


@require_http_methods(["GET"])
def raw_sql_demo(request):
    """
    SQL RAW en Django:
    - django.db.connection.cursor()
    - placeholders parametrizados (evita SQL injection)
    - útil para casos puntuales: SQL específico del motor / tuning
    """
    return JsonResponse({"raw_sales_by_category": raw_sql_sales_by_category()})