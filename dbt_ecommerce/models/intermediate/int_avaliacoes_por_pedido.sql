-- Um pedido pode receber mais de uma avaliação. Vale a mais recente.
with ordenadas as (
    select
        pedido_id,
        nota,
        row_number() over (
            partition by pedido_id
            order by criada_em desc, avaliacao_id
        ) as posicao
    from {{ ref('stg_olist__avaliacoes') }}
)

select pedido_id, nota
from ordenadas
where posicao = 1
