-- Produto com a categoria traduzida. Categoria sem tradução não some: vira
-- "sem_traducao", para a soma por categoria continuar batendo com o total.
select
    p.produto_id,
    coalesce(p.categoria, 'sem_categoria')                          as categoria,
    coalesce(c.categoria_em_ingles, 'sem_traducao')                 as categoria_em_ingles,
    p.peso_g,
    p.comprimento_cm * p.altura_cm * p.largura_cm                   as volume_cm3,
    p.quantidade_de_fotos
from {{ ref('stg_olist__produtos') }} as p
left join {{ ref('stg_olist__categorias') }} as c
    on c.categoria = p.categoria
