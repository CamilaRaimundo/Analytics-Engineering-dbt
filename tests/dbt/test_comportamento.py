"""Comportamentos que só aparecem quando o dado muda entre duas execuções:
carga incremental, histórico SCD2 e falha de qualidade."""

from __future__ import annotations

import duckdb
import pytest

from warehouse_dbt.executor import FalhaNoDbt, rodar


def _executar(banco, sql: str) -> list[tuple[object, ...]]:
    with duckdb.connect(str(banco)) as conexao:
        return conexao.execute(sql).fetchall()


class TestIncremental:
    def test_pedido_novo_entra_sem_duplicar_os_antigos(self, banco_proprio):
        _executar(
            banco_proprio,
            """
            insert into raw.olist_orders
            select 'ord-99', customer_id, 'delivered',
                   order_purchase_timestamp + interval 40 day,
                   order_approved_at + interval 40 day,
                   order_delivered_carrier_date + interval 40 day,
                   order_delivered_customer_date + interval 40 day,
                   order_estimated_delivery_date + interval 40 day
            from raw.olist_orders where order_id = 'ord-06'
            """,
        )
        rodar(["run", "--select", "fct_pedidos"], banco_proprio)
        [(total, distintos)] = _executar(
            banco_proprio, "select count(*), count(distinct pedido_id) from marts.fct_pedidos"
        )
        assert total == distintos == 9

    def test_pedido_que_muda_de_status_e_substituido(self, banco_proprio):
        _executar(
            banco_proprio,
            "update raw.olist_orders set order_status = 'delivered' where order_id = 'ord-08'",
        )
        rodar(["run", "--select", "fct_pedidos"], banco_proprio)
        linhas = _executar(
            banco_proprio, "select status from marts.fct_pedidos where pedido_id = 'ord-08'"
        )
        assert linhas == [("delivered",)]


class TestSnapshot:
    def test_mudanca_de_categoria_fecha_a_linha_antiga(self, banco_proprio):
        _executar(
            banco_proprio,
            "update raw.olist_products set product_category_name = 'informatica' "
            "where product_id = 'pro-01'",
        )
        rodar(["snapshot"], banco_proprio)
        linhas = _executar(
            banco_proprio,
            "select categoria, dbt_valid_to is null as vigente "
            "from snapshots.snp_produtos where produto_id = 'pro-01' order by dbt_valid_from",
        )
        assert linhas == [("eletronicos", False), ("informatica", True)]


class TestQualidade:
    def test_preco_negativo_bloqueia_o_build(self, banco_proprio):
        _executar(
            banco_proprio,
            "update raw.olist_order_items set price = -10 where order_id = 'ord-01' and order_item_id = 1",
        )
        with pytest.raises(FalhaNoDbt, match="nao_negativo"):
            rodar(["build"], banco_proprio)

    def test_pedido_de_cliente_inexistente_bloqueia_o_build(self, banco_proprio):
        _executar(
            banco_proprio,
            "update raw.olist_orders set customer_id = 'cli-fantasma' where order_id = 'ord-05'",
        )
        with pytest.raises(FalhaNoDbt, match="relationships"):
            rodar(["build"], banco_proprio)
