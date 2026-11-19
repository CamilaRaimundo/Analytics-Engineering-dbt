{#
  Arredonda valor monetário para duas casas.

  Soma de float acumula erro na terceira casa, e o teste que compara receita
  do mart com a soma dos itens falharia por 0,000001. Arredondar no mesmo
  ponto, sempre por esta macro, deixa a comparação exata.
#}
{% macro centavos(expressao) -%}
    round(cast({{ expressao }} as decimal(18, 4)), 2)
{%- endmacro %}
