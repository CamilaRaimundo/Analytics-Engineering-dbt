"""Carga da camada raw no DuckDB.

O dbt transforma; ele não extrai. Este módulo faz o papel da ferramenta de
ingestão (Airbyte, Fivetran, Data Factory): coloca as tabelas de origem no
schema `raw`, do jeito que vieram.

Três origens possíveis:

* `teste`: as nove tabelas do SQL Analítico com valores calculados à mão;
* `escala`: a base em escala do SQL Analítico, com o esquema e as proporções da Olist;
* uma pasta com os CSVs reais da Olist, baixados do Kaggle.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

import duckdb
import pandas as pd

from shared.registro import obter
from shared.semente import Semente
from sql_ecommerce.infrastructure import base_em_escala, fixture

_log = obter("analytics_dbt.carga")

TABELAS_DA_OLIST: Mapping[str, str] = {
    "olist_customers": "olist_customers_dataset.csv",
    "olist_sellers": "olist_sellers_dataset.csv",
    "olist_products": "olist_products_dataset.csv",
    "product_category_translation": "product_category_name_translation.csv",
    "olist_orders": "olist_orders_dataset.csv",
    "olist_order_items": "olist_order_items_dataset.csv",
    "olist_order_payments": "olist_order_payments_dataset.csv",
    "olist_order_reviews": "olist_order_reviews_dataset.csv",
}


class OrigemInvalida(ValueError):
    """A origem pedida não existe ou está incompleta."""


def tabelas_de_teste() -> dict[str, pd.DataFrame]:
    return fixture.montar().como_dicionario()


def tabelas_em_escala(pedidos: int, semente: int) -> dict[str, pd.DataFrame]:
    return base_em_escala.gerar(pedidos, Semente(semente)).tabelas


def tabelas_dos_csvs(pasta: Path) -> dict[str, pd.DataFrame]:
    faltando = [nome for nome in TABELAS_DA_OLIST.values() if not (pasta / nome).is_file()]
    if faltando:
        raise OrigemInvalida(f"faltam CSVs da Olist em {pasta}: {', '.join(faltando)}")
    return {tabela: pd.read_csv(pasta / arquivo) for tabela, arquivo in TABELAS_DA_OLIST.items()}


def gravar_raw(banco: Path, tabelas: Mapping[str, pd.DataFrame]) -> dict[str, int]:
    """Substitui o schema raw inteiro e devolve as linhas por tabela.

    O nome da tabela vem de uma lista fechada, nunca de entrada livre: é o
    único ponto em que ele entra no SQL, e por isso é conferido aqui.
    """
    desconhecidas = set(tabelas) - set(TABELAS_DA_OLIST) - {"olist_geolocation"}
    if desconhecidas:
        raise OrigemInvalida(f"tabela fora da lista da Olist: {sorted(desconhecidas)}")

    banco.parent.mkdir(parents=True, exist_ok=True)
    contagem: dict[str, int] = {}
    with duckdb.connect(str(banco)) as conexao:
        conexao.execute("create schema if not exists raw")
        for nome, df in tabelas.items():
            conexao.register("_origem", df)
            # Nome conferido contra a lista fechada no início da função.
            conexao.execute(f"create or replace table raw.{nome} as select * from _origem")  # nosec B608
            conexao.unregister("_origem")
            contagem[nome] = len(df)
    _log.info("raw carregada", extra={"tabelas": len(contagem), "linhas": sum(contagem.values())})
    return contagem
