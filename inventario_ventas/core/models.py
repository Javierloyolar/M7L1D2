from django.db import models
from django.core.validators import MinValueValidator

# ============================================================
# MODELOS (Tablas) → base de las MIGRACIONES
# ============================================================
# - Cada modelo representa una tabla.
# - Cada field representa una columna.
# - Las FK representan relaciones (JOIN) entre tablas.
# - El ORM genera SQL según el motor configurado (ENGINE).
# ============================================================

class Category(models.Model):
    # Índice y unicidad para demostrar constraints en migraciones
    name = models.CharField(max_length=120, unique=True, db_index=True)

    def __str__(self) -> str:
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    sku = models.CharField(max_length=40, unique=True, db_index=True)
    name = models.CharField(max_length=180, db_index=True)
    price = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    stock = models.IntegerField(default=0)

    # Campos típicos para auditoría (útiles en reportes y filtros)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Ejemplo de constraint compuesto (enseña migraciones y performance)
        indexes = [
            models.Index(fields=["category", "is_active"]),
        ]

    def __str__(self) -> str:
        return f"{self.sku} - {self.name}"


class InventoryMovement(models.Model):
    # Movimientos de inventario para demostrar agregaciones y consultas temporales
    IN = "IN"
    OUT = "OUT"
    ADJUST = "ADJ"

    MOVEMENT_TYPES = [
        (IN, "Ingreso"),
        (OUT, "Salida"),
        (ADJUST, "Ajuste"),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="movements")
    movement_type = models.CharField(max_length=3, choices=MOVEMENT_TYPES)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])

    # Campo libre para demostrar evolución de esquema (migración posterior):
    # note = models.CharField(max_length=255, blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["product", "created_at"]),
            models.Index(fields=["movement_type", "created_at"]),
        ]


class Sale(models.Model):
    # Venta: registra producto, cantidad y total.
    # "total" se guarda para reportes (y para evitar recalcular si cambia el precio)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="sales")
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    total = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["created_at"]),
            models.Index(fields=["product", "created_at"]),
        ]