{% snapshot snp_produtos %}

{#
  Histórico do cadastro de produto (SCD tipo 2).

  Quando a categoria de um produto muda, a linha antiga é fechada
  (dbt_valid_to preenchido) e uma nova é aberta. Sem isso, a receita
  histórica por categoria muda sozinha toda vez que alguém recategoriza um
  produto, e o relatório do mês passado deixa de bater com o que foi
  apresentado.
#}

{{
    config(
        unique_key='produto_id',
        strategy='check',
        check_cols=['categoria', 'peso_g']
    )
}}

select produto_id, categoria, peso_g
from {{ ref('stg_olist__produtos') }}

{% endsnapshot %}
