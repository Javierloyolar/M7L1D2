from django.urls import path
from .views import (
    orm_crud_demo,
    orm_reports_demo,
    raw_sql_demo,
)

urlpatterns = [
    # ORM: CRUD + QuerySet + joins
    path("demo/orm/crud/", orm_crud_demo),

    # ORM: agregaciones, group by, annotate, subqueries
    path("demo/orm/reports/", orm_reports_demo),

    # RAW SQL: cursor + parámetros seguros + comparación con ORM
    path("demo/raw-sql/", raw_sql_demo),
]