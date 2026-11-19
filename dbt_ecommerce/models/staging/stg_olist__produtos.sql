-- O dataset original grava "lenght" (com erro de grafia). O nome corrigido
-- aparece só aqui, e o resto do projeto nunca vê o erro.
select
    product_id                              as produto_id,
    nullif(trim(product_category_name), '') as categoria,
    product_name_lenght                     as tamanho_do_nome,
    product_description_lenght              as tamanho_da_descricao,
    product_photos_qty                      as quantidade_de_fotos,
    product_weight_g                        as peso_g,
    product_length_cm                       as comprimento_cm,
    product_height_cm                       as altura_cm,
    product_width_cm                        as largura_cm
from {{ source('olist', 'olist_products') }}
