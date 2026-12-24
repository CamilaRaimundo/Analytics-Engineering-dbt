"""O warehouse construído sobre a base de teste do SQL Analítico.

A base tem oito pedidos com valores calculados à mão no SQL Analítico. O Analytics Engineering chega aos
mesmos números por outro caminho (dbt, camadas, JOIN depois de agregar), e
os dois projetos precisam concordar.
"""

from __future__ import annotations

import json
from decimal import Decimal

import pytest

from sql_ecommerce.infrastructure.fixture import ESPERADO


def test_build_passa_sem_falha_nem_aviso(warehouse):
    _, resultado = warehouse
    assert resultado.sucesso
    assert resultado.falhas() == []
    assert resultado.avisos() == []


def test_build_inclui_teste_unitario_e_snapshot(warehouse):
    _, resultado = warehouse
    tipos = {no.split(".")[0] for no in resultado.nos}
    assert {"model", "test", "unit_test", "snapshot"} <= tipos


def test_receita_bate_com_o_valor_calculado_a_mao(consultar):
    [(receita,)] = consultar("select sum(receita) from marts.mart_receita_mensal")
    assert receita == Decimal(str(ESPERADO["receita_total"]))


def test_ticket_medio_bate_com_o_p3(consultar):
    [(receita, pedidos)] = consultar(
        "select sum(receita), sum(pedidos_entregues) from marts.mart_receita_mensal"
    )
    assert float(receita) / pedidos == pytest.approx(ESPERADO["ticket_medio"])


def test_recompra_pela_pessoa_bate_com_o_p3(consultar):
    [(pessoas, recorrentes, taxa)] = consultar("select * from marts.mart_recompra")
    assert pessoas == ESPERADO["pessoas_distintas"]
    assert recorrentes == ESPERADO["pessoas_com_recompra"]
    assert float(taxa) == pytest.approx(ESPERADO["taxa_de_recompra"])


def test_fato_nao_sofre_fan_out(consultar):
    [(pedidos_na_fato,)] = consultar("select count(*) from marts.fct_pedidos")
    [(pedidos_na_origem,)] = consultar("select count(*) from raw.olist_orders")
    assert pedidos_na_fato == pedidos_na_origem


def test_pedido_com_tres_itens_tem_valor_total_certo(consultar):
    [(itens, total)] = consultar(
        "select quantidade_de_itens, valor_total from marts.fct_pedidos where pedido_id = 'ord-01'"
    )
    assert itens == ESPERADO["itens_do_ord_01"]
    assert total == Decimal("198.00")


def test_calendario_nao_tem_buraco(consultar):
    [(dias, inicio, fim)] = consultar("select count(*), min(data), max(data) from marts.dim_datas")
    assert dias == (fim - inicio).days + 1


def test_texto_livre_da_avaliacao_nao_chega_ao_warehouse(consultar):
    colunas = {
        nome
        for (nome,) in consultar(
            "select column_name from information_schema.columns "
            "where table_schema in ('staging', 'marts')"
        )
    }
    assert not {"review_comment_title", "review_comment_message"} & colunas


def test_modelos_de_core_tem_contrato(warehouse):
    banco, _ = warehouse
    manifesto = json.loads(
        (banco.parent / "dbt_target" / "manifest.json").read_text(encoding="utf-8")
    )
    core = [
        no
        for no in manifesto["nodes"].values()
        if no["resource_type"] == "model" and "core" in no["fqn"]
    ]
    assert len(core) == 6
    assert all(no["config"]["contract"]["enforced"] for no in core)


def test_exposures_apontam_para_os_marts(warehouse):
    banco, _ = warehouse
    manifesto = json.loads(
        (banco.parent / "dbt_target" / "manifest.json").read_text(encoding="utf-8")
    )
    painel = manifesto["exposures"]["exposure.dbt_ecommerce.painel_comercial"]
    assert "model.dbt_ecommerce.fct_pedidos" in painel["depends_on"]["nodes"]
