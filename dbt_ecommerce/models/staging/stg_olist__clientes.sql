-- Um registro por customer_id, que na Olist muda a cada pedido.
-- A pessoa é pessoa_id (customer_unique_id). Os marts agregam por ela.
select
    customer_id                                             as cliente_pedido_id,
    customer_unique_id                                      as pessoa_id,
    lpad(cast(customer_zip_code_prefix as varchar), 5, '0') as cep_prefixo,
    lower(trim(customer_city))                              as cidade,
    upper(trim(customer_state))                             as uf
from {{ source('olist', 'olist_customers') }}
