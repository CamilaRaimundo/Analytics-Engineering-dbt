-- Grão: uma pessoa (pessoa_id), e não um customer_id.
--
-- Contar cliente por customer_id dá o número de pedidos, porque a Olist cria
-- um id novo a cada compra. Esta dimensão resolve isso na fonte: quem
-- consumir não consegue errar.
with pedidos_por_pessoa as (
    select
        c.pessoa_id,
        c.cidade,
        c.uf,
        p.comprado_em,
        p.status = 'delivered' as entregue,
        row_number() over (
            partition by c.pessoa_id
            order by p.comprado_em desc, p.pedido_id
        ) as mais_recente
    from {{ ref('stg_olist__clientes') }} as c
    left join {{ ref('stg_olist__pedidos') }} as p
        on p.cliente_pedido_id = c.cliente_pedido_id
),

resumo as (
    select
        pessoa_id,
        count(comprado_em)                     as quantidade_de_pedidos,
        count(*) filter (where entregue)       as pedidos_entregues,
        min(comprado_em)                       as primeira_compra_em,
        max(comprado_em)                       as ultima_compra_em
    from pedidos_por_pessoa
    group by pessoa_id
)

select
    r.pessoa_id,
    p.cidade,
    p.uf,
    r.quantidade_de_pedidos,
    r.pedidos_entregues,
    r.primeira_compra_em,
    r.ultima_compra_em,
    -- Recorrente é quem recebeu mais de uma compra. Pedido cancelado não é
    -- compra: contar ele faria a recompra subir com o cancelamento.
    r.pedidos_entregues > 1 as recorrente
from resumo as r
inner join pedidos_por_pessoa as p
    on p.pessoa_id = r.pessoa_id
   and p.mais_recente = 1
