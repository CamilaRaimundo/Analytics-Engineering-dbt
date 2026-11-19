-- Grão: um item de pedido. É a fato para análise por produto, categoria e
-- vendedor, que a fct_pedidos não responde porque agrega os itens.
select
    i.item_id,
    i.pedido_id,
    i.item_numero,
    i.produto_id,
    i.vendedor_id,
    f.pessoa_id,
    f.data_da_compra,
    f.entregue,
    i.valor_produto,
    i.valor_frete,
    {{ centavos('i.valor_produto + i.valor_frete') }} as valor_total
from {{ ref('stg_olist__itens_pedido') }} as i
inner join {{ ref('fct_pedidos') }} as f
    on f.pedido_id = i.pedido_id
