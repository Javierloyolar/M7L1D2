from __future__ import annotations

from django.db import connection

# ============================================================
# SQL en Django (RAW SQL)
# ============================================================
# - Se usa cuando necesitas SQL explícito.
# - SIEMPRE usa parámetros (%s) para evitar inyección.
# - El SQL puede variar por motor (SQLite vs PostgreSQL vs MySQL vs Oracle).
# - Django ORM es preferido por portabilidad, pero RAW SQL es una herramienta real.
# ============================================================

def raw_sql_sales_by_category():
    """
    Reporte: ventas por categoría usando SQL manual.

    SQL conceptual:
      SELECT c.name, SUM(s.total) as income
      FROM core_sale s
      JOIN core_product p ON s.product_id = p.id
      JOIN core_category c ON p.category_id = c.id
      GROUP BY c.name
      ORDER BY income DESC;

    Nota: nombres de tablas por defecto = app_label + model
          core_sale, core_product, core_category
    """
    sql = """
        SELECT
            c.name AS category,
            COALESCE(SUM(s.total), 0) AS income
        FROM core_sale s
        JOIN core_product p ON s.product_id = p.id
        JOIN core_category c ON p.category_id = c.id
        GROUP BY c.name
        ORDER BY income DESC
    """

    with connection.cursor() as cursor:
        cursor.execute(sql)
        rows = cursor.fetchall()

    return [{"category": r[0], "income": str(r[1])} for r in rows]