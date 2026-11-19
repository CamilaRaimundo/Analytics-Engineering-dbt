select
    trim(product_category_name)         as categoria,
    trim(product_category_name_english) as categoria_em_ingles
from {{ source('olist', 'product_category_translation') }}
