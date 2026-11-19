select
    vendedor_id,
    cidade,
    uf
from {{ ref('stg_olist__vendedores') }}
