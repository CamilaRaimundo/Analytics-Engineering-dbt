"""Permite rodar com `python -m warehouse_dbt`."""

from warehouse_dbt.cli import app

app(prog_name="analytics-dbt")
