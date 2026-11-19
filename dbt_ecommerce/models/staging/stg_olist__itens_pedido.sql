-- Grão: um item de um pedido. A chave natural é composta (pedido_id,
-- item_numero), e item_id existe para o teste de unicidade ter uma coluna só.
select
    order_id || '-' || cast(order_item_id as varchar) as item_id,
    order_id                                          as pedido_id,
    order_item_id                                     as item_numero,
    product_id                                        as produto_id,
    seller_id                                         as vendedor_id,
    cast(shipping_limit_date as timestamp)            as limite_de_postagem_em,
    {{ centavos('price') }}                           as valor_produto,
    {{ centavos('freight_value') }}                   as valor_frete
from {{ source('olist', 'olist_order_items') }}
