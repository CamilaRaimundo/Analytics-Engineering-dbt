-- Um pedido pode ter vários pagamentos (cartão mais voucher, por exemplo).
-- A forma principal é a de maior valor, com a sequência como desempate para
-- o resultado não mudar entre execuções.
with ordenados as (
    select
        *,
        row_number() over (
            partition by pedido_id
            order by valor_pago desc, sequencia
        ) as posicao
    from {{ ref('stg_olist__pagamentos') }}
)

select
    pedido_id,
    count(*)                                              as quantidade_de_pagamentos,
    {{ centavos('sum(valor_pago)') }}                     as valor_pago,
    max(parcelas)                                         as parcelas,
    max(case when posicao = 1 then forma_de_pagamento end) as forma_principal
from ordenados
group by pedido_id
