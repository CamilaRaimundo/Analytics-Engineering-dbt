select
    order_id || '-' || cast(payment_sequential as varchar) as pagamento_id,
    order_id                                               as pedido_id,
    payment_sequential                                     as sequencia,
    lower(trim(payment_type))                              as forma_de_pagamento,
    payment_installments                                   as parcelas,
    {{ centavos('payment_value') }}                        as valor_pago
from {{ source('olist', 'olist_order_payments') }}
