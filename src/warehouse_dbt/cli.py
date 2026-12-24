"""Linha de comando do Analytics Engineering.

python -m warehouse_dbt construir   carrega a raw e roda `dbt build` (modelos, snapshot, testes)
python -m warehouse_dbt documentar  gera a documentação navegável do dbt (catálogo e linhagem)
python -m warehouse_dbt resultados  grava o resumo que o site do portfólio lê
"""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path
from typing import Annotated

import duckdb
import typer
from rich.console import Console

from shared.execucao import atual, medir
from shared.registro import configurar
from shared.resultados import gravar_resultados
from warehouse_dbt.carga import gravar_raw, tabelas_de_teste, tabelas_dos_csvs, tabelas_em_escala
from warehouse_dbt.executor import rodar

app = typer.Typer(
    help="Data warehouse de e-commerce com dbt.", no_args_is_help=True, add_completion=False
)
console = Console()

BANCO_PADRAO = Path("data/warehouse.duckdb")
MAX_PEDIDOS = 500_000


class Origem(StrEnum):
    teste = "teste"
    escala = "escala"
    csv = "csv"


def _carregar(
    origem: Origem, banco: Path, pedidos: int, semente: int, pasta_csv: Path | None
) -> None:
    if origem is Origem.teste:
        tabelas = tabelas_de_teste()
    elif origem is Origem.escala:
        tabelas = tabelas_em_escala(pedidos, semente)
    else:
        if pasta_csv is None:
            raise typer.BadParameter("--pasta-csv é obrigatório com --origem csv")
        tabelas = tabelas_dos_csvs(pasta_csv)
    gravar_raw(banco, tabelas)


@app.callback()
def principal(verboso: Annotated[bool, typer.Option("--verboso", "-v")] = False) -> None:
    configurar("DEBUG" if verboso else "INFO")


@app.command()
@medir("analytics_dbt", "construir")
def construir(
    origem: Annotated[Origem, typer.Option()] = Origem.escala,
    pedidos: Annotated[int, typer.Option(min=10, max=MAX_PEDIDOS)] = 20_000,
    semente: Annotated[int, typer.Option()] = 20261016,
    pasta_csv: Annotated[Path | None, typer.Option(help="Pasta com os CSVs da Olist")] = None,
    banco: Annotated[Path, typer.Option()] = BANCO_PADRAO,
) -> None:
    """Carrega a raw e roda o dbt build inteiro."""
    _carregar(origem, banco, pedidos, semente, pasta_csv)
    # A raw acabou de ser trocada inteira, então o incremental não serve: ele
    # reprocessaria só os últimos 30 dias e manteria os pedidos antigos com o
    # valor da carga anterior. O full refresh reconstrói a fato do zero.
    resultado = rodar(["build", "--full-refresh"], banco)
    atual().contar("nos_dbt", len(resultado.nos))
    atual().contar("avisos_dbt", len(resultado.avisos()))
    console.print(f"[green]{len(resultado.nos)} nós construídos e testados[/green]")
    for aviso in resultado.avisos():
        console.print(f"[yellow]aviso: {aviso}[/yellow]")


@app.command()
def documentar(banco: Annotated[Path, typer.Option()] = BANCO_PADRAO) -> None:
    """Gera o catálogo e o grafo de linhagem em data/dbt_target."""
    rodar(["docs", "generate"], banco)
    console.print(f"documentação em {banco.parent / 'dbt_target'} (abra index.html)")


@app.command()
def resultados(
    banco: Annotated[Path, typer.Option()] = BANCO_PADRAO,
    destino: Annotated[Path, typer.Option()] = Path("resultados/resultados.json"),
) -> None:
    """Lê os marts já construídos e grava o resumo para o site."""
    with duckdb.connect(str(banco)) as conexao:
        receita = conexao.execute("select * from marts.mart_receita_mensal order by ano_mes").df()
        [(pessoas, recorrentes, taxa)] = conexao.execute(
            "select * from marts.mart_recompra"
        ).fetchall()
        [(pedidos, itens)] = conexao.execute(
            "select (select count(*) from marts.fct_pedidos), (select count(*) from marts.fct_itens_pedido)"
        ).fetchall()
        [(atraso,)] = conexao.execute(
            "select avg(case when atrasou then 1.0 else 0.0 end) from marts.fct_pedidos where entregue"
        ).fetchall()

    dados = {
        "projeto": "Analytics-Engineering-dbt",
        "dados": "simulados no esquema da Olist",
        "pedidos": pedidos,
        "itens": itens,
        "pessoas": pessoas,
        "pessoas_recorrentes": recorrentes,
        "taxa_de_recompra_pct": float(taxa),
        "taxa_de_atraso": float(atraso),
        "receita_total": float(receita["receita"].sum()),
        "receita_mensal": receita[["ano_mes", "pedidos_entregues", "receita", "ticket_medio"]],
    }
    gravar_resultados(dados, destino)
    console.print(f"[green]resultados gravados em {destino}[/green]")
