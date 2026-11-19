select
    order_id                                         as pedido_id,
    customer_id                                      as cliente_pedido_id,
    lower(trim(order_status))                        as status,
    cast(order_purchase_timestamp as timestamp)      as comprado_em,
    cast(order_approved_at as timestamp)             as aprovado_em,
    cast(order_delivered_carrier_date as timestamp)  as postado_em,
    cast(order_delivered_customer_date as timestamp) as entregue_em,
    cast(order_estimated_delivery_date as timestamp) as prazo_estimado_em
from {{ source('olist', 'olist_orders') }}
