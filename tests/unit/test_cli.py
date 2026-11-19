from __future__ import annotations

import json

from typer.testing import CliRunner

from warehouse_dbt.cli import app

runner = CliRunner()


def test_construir_e_gravar_resultados(tmp_path):
    banco = tmp_path / "w.duckdb"
    saida = runner.invoke(app, ["construir", "--origem", "teste", "--banco", str(banco)])
    assert saida.exit_code == 0, saida.output

    destino = tmp_path / "r.json"
    saida = runner.invoke(app, ["resultados", "--banco", str(banco), "--destino", str(destino)])
    assert saida.exit_code == 0, saida.output
    dados = json.loads(destino.read_text(encoding="utf-8"))
    assert dados["receita_total"] == 1110.0
    assert dados["taxa_de_recompra_pct"] == 20.0


def test_origem_csv_sem_pasta_e_recusada(tmp_path):
    saida = runner.invoke(
        app, ["construir", "--origem", "csv", "--banco", str(tmp_path / "w.duckdb")]
    )
    assert saida.exit_code != 0


def test_construir_de_novo_nao_mantem_pedido_da_carga_anterior(tmp_path):
    """Regressão: com a fato incremental, reconstruir sobre uma raw nova
    mantinha os pedidos antigos com o valor da carga anterior."""
    import duckdb

    banco = tmp_path / "w.duckdb"
    runner.invoke(app, ["construir", "--pedidos", "300", "--semente", "1", "--banco", str(banco)])
    saida = runner.invoke(
        app, ["construir", "--pedidos", "300", "--semente", "2", "--banco", str(banco)]
    )
    assert saida.exit_code == 0, saida.output
    with duckdb.connect(str(banco)) as conexao:
        [(diferentes,)] = conexao.execute(
            "select count(*) from marts.fct_pedidos f "
            "join staging.stg_olist__pedidos p using (pedido_id) "
            "where f.comprado_em <> p.comprado_em"
        ).fetchall()
    assert diferentes == 0
