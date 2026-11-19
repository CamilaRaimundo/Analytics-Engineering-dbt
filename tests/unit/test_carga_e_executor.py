from __future__ import annotations

import duckdb
import pandas as pd
import pytest

from warehouse_dbt.carga import (
    TABELAS_DA_OLIST,
    OrigemInvalida,
    gravar_raw,
    tabelas_dos_csvs,
    tabelas_em_escala,
)
from warehouse_dbt.executor import rodar


def test_csv_faltando_e_recusado_com_o_nome_do_arquivo(tmp_path):
    with pytest.raises(OrigemInvalida, match=r"olist_orders_dataset.csv"):
        tabelas_dos_csvs(tmp_path)


def test_csvs_completos_sao_lidos(tmp_path):
    for arquivo in TABELAS_DA_OLIST.values():
        pd.DataFrame({"coluna": [1]}).to_csv(tmp_path / arquivo, index=False)
    assert set(tabelas_dos_csvs(tmp_path)) == set(TABELAS_DA_OLIST)


def test_tabela_fora_da_lista_nao_entra_no_sql(tmp_path):
    with pytest.raises(OrigemInvalida):
        gravar_raw(tmp_path / "b.duckdb", {"x; drop schema raw": pd.DataFrame({"a": [1]})})


def test_gravar_raw_substitui_e_conta(tmp_path):
    banco = tmp_path / "b.duckdb"
    contagem = gravar_raw(banco, tabelas_em_escala(200, 7))
    assert contagem["olist_orders"] == 200
    with duckdb.connect(str(banco)) as conexao:
        [(n,)] = conexao.execute("select count(*) from raw.olist_orders").fetchall()
    assert n == 200


def test_executor_recusa_comando_fora_da_lista(tmp_path):
    with pytest.raises(ValueError, match="não permitido"):
        rodar(["run-operation", "drop_everything"], tmp_path / "b.duckdb")
