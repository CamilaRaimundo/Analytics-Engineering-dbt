-- O texto do comentário fica de fora de propósito: é texto livre escrito
-- pelo cliente, pode conter dado pessoal, e nenhum indicador precisa dele.
-- Minimização (LGPD, art. 6º, III) começa por não carregar o que não se usa.
select
    review_id                                  as avaliacao_id,
    order_id                                   as pedido_id,
    review_score                               as nota,
    cast(review_creation_date as timestamp)    as criada_em,
    cast(review_answer_timestamp as timestamp) as respondida_em
from {{ source('olist', 'olist_order_reviews') }}
