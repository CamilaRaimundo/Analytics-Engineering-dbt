"""Fixtures do Analytics Engineering.

Construir o warehouse leva alguns segundos, então a base de teste é
construída uma vez por sessão. Testes que alteram a raw (incremental,
snapshot, falha injetada) criam o próprio banco temporário.
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

from warehouse_dbt.carga import gravar_raw, tabelas_de_teste
from warehouse_dbt.executor import ResultadoDoDbt, rodar


@pytest.fixture(scope="session")
def warehouse(tmp_path_factory) -> tuple[Path, ResultadoDoDbt]:
    banco = tmp_path_factory.mktemp("warehouse") / "teste.duckdb"
    gravar_raw(banco, tabelas_de_teste())
    return banco, rodar(["build"], banco)


@pytest.fixture
def consultar(warehouse):
    banco, _ = warehouse

    def _consultar(sql: str) -> list[tuple[object, ...]]:
        with duckdb.connect(str(banco)) as conexao:
            return conexao.execute(sql).fetchall()

    return _consultar


@pytest.fixture
def banco_proprio(tmp_path) -> Path:
    banco = tmp_path / "proprio.duckdb"
    gravar_raw(banco, tabelas_de_teste())
    rodar(["build"], banco)
    return banco
