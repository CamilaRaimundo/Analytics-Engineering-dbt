{#
  Falha para cada linha com valor negativo na coluna.

  Valor monetário negativo em pedido é estorno gravado no lugar errado. O
  not_null do dbt não pega isso, e a receita cai sem nenhum aviso.
#}
{% test nao_negativo(model, column_name) %}
select {{ column_name }}
from {{ model }}
where {{ column_name }} < 0
{% endtest %}
