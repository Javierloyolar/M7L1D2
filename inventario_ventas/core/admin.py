from django.contrib import admin
from .models import Category, Product, InventoryMovement, Sale

# Admin sirve para demostrar integración ORM + CRUD sin escribir SQL manual.
# (Alta utilidad didáctica en cursos)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ["name"]
    list_display = ["id", "name"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    search_fields = ["sku", "name"]
    list_filter = ["category", "is_active"]
    list_display = ["id", "sku", "name", "category", "price", "stock", "is_active", "created_at"]
    ordering = ["-created_at"]


@admin.register(InventoryMovement)
class InventoryMovementAdmin(admin.ModelAdmin):
    list_filter = ["movement_type", "created_at"]
    list_display = ["id", "product", "movement_type", "quantity", "created_at"]
    ordering = ["-created_at"]


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_filter = ["created_at"]
    list_display = ["id", "product", "quantity", "unit_price", "total", "created_at"]
    ordering = ["-created_at"]