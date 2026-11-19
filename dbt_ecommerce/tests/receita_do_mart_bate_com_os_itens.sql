-- A receita do mart mensal tem de ser igual à soma dos itens dos pedidos
-- entregues, calculada por outro caminho. Se não for, algum JOIN perdeu ou
-- duplicou linha. O teste falha devolvendo a diferença.
with pelo_mart as (
    select sum(receita) as total from {{ ref('mart_receita_mensal') }}
),

pelos_itens as (
    select sum(i.valor_produto + i.valor_frete) as total
    from {{ ref('stg_olist__itens_pedido') }} as i
    inner join {{ ref('stg_olist__pedidos') }} as p
        on p.pedido_id = i.pedido_id
    where p.status = 'delivered'
)

select m.total as pelo_mart, i.total as pelos_itens
from pelo_mart as m
cross join pelos_itens as i
where abs(coalesce(m.total, 0) - coalesce(i.total, 0)) > 0.01
