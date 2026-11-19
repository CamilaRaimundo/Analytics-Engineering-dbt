{{
    config(
        materialized='incremental',
        unique_key='pedido_id',
        incremental_strategy='delete+insert',
        on_schema_change='fail'
    )
}}

-- Grão: um pedido.
--
-- Incremental: numa base real, reprocessar todos os pedidos a cada carga
-- custa mais a cada dia. Aqui só entram os pedidos comprados a partir do
-- último já carregado, e o delete+insert pela chave garante que um pedido que
-- mudou de status (enviado e depois entregue) seja substituído, não duplicado.
--
-- A janela de 30 dias para trás existe porque o status de um pedido muda
-- depois da compra. Sem ela, um pedido comprado ontem e entregue hoje ficaria
-- para sempre como "enviado".
with pedidos as (
    select *
    from {{ ref('stg_olist__pedidos') }}
    {% if is_incremental() %}
    where comprado_em >= (
        select coalesce(max(comprado_em), timestamp '1900-01-01') - interval 30 day
        from {{ this }}
    )
    {% endif %}
)

select
    p.pedido_id,
    c.pessoa_id,
    p.status,
    p.status = 'delivered'                                   as entregue,
    p.comprado_em,
    cast(p.comprado_em as date)                              as data_da_compra,
    p.entregue_em,
    p.prazo_estimado_em,
    case
        when p.entregue_em is null then null
        else date_diff('day', p.comprado_em, p.entregue_em)
    end                                                      as dias_para_entregar,
    case
        when p.entregue_em is null then null
        else date_diff('day', p.prazo_estimado_em, p.entregue_em)
             > {{ var('tolerancia_de_atraso_dias') }}
    end                                                      as atrasou,
    coalesce(i.quantidade_de_itens, 0)                       as quantidade_de_itens,
    coalesce(i.valor_produtos, 0)                            as valor_produtos,
    coalesce(i.valor_frete, 0)                               as valor_frete,
    coalesce(i.valor_total, 0)                               as valor_total,
    coalesce(pg.valor_pago, 0)                               as valor_pago,
    pg.forma_principal                                       as forma_de_pagamento,
    pg.parcelas,
    a.nota
from pedidos as p
inner join {{ ref('stg_olist__clientes') }} as c
    on c.cliente_pedido_id = p.cliente_pedido_id
left join {{ ref('int_itens_por_pedido') }} as i
    on i.pedido_id = p.pedido_id
left join {{ ref('int_pagamentos_por_pedido') }} as pg
    on pg.pedido_id = p.pedido_id
left join {{ ref('int_avaliacoes_por_pedido') }} as a
    on a.pedido_id = p.pedido_id
