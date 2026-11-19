-- Receita mensal dos pedidos entregues, com a variação sobre o mês anterior.
--
-- Receita aqui é o valor dos itens mais o frete dos pedidos entregues. A
-- regra mora num lugar só (fct_pedidos.entregue), então se a área decidir
-- que pedido enviado também conta, muda-se uma linha e todo consumidor
-- acompanha.
with por_mes as (
    select
        strftime(data_da_compra, '%Y-%m')     as ano_mes,
        count(*)                              as pedidos_entregues,
        count(distinct pessoa_id)             as pessoas,
        {{ centavos('sum(valor_total)') }}    as receita
    from {{ ref('fct_pedidos') }}
    where entregue
    group by 1
)

select
    ano_mes,
    pedidos_entregues,
    pessoas,
    receita,
    {{ centavos('receita / nullif(pedidos_entregues, 0)') }} as ticket_medio,
    lag(receita) over (order by ano_mes)                     as receita_mes_anterior,
    round(
        (receita - lag(receita) over (order by ano_mes))
        / nullif(lag(receita) over (order by ano_mes), 0),
        4
    )                                                        as variacao_sobre_mes_anterior
from por_mes
