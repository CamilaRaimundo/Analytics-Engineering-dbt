-- Agrega os itens no grão do pedido ANTES de qualquer junção.
--
-- Juntar itens e pagamentos direto no pedido multiplica as linhas: um pedido
-- com 3 itens e 2 pagamentos vira 6 linhas, e a receita sai inflada sem
-- nenhum erro. Agregando cada lado primeiro, o JOIN é de um para um.
select
    pedido_id,
    count(*)                                   as quantidade_de_itens,
    count(distinct vendedor_id)                as quantidade_de_vendedores,
    {{ centavos('sum(valor_produto)') }}       as valor_produtos,
    {{ centavos('sum(valor_frete)') }}         as valor_frete,
    {{ centavos('sum(valor_produto + valor_frete)') }} as valor_total
from {{ ref('stg_olist__itens_pedido') }}
group by pedido_id
