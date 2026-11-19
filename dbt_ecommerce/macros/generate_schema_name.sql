{#
  Usa o nome do schema da configuração como está, sem o prefixo do target.

  O padrão do dbt gera "main_staging", "main_marts". Para quem consome no
  Power BI, "marts.fct_pedidos" é o nome que faz sentido.
#}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {%- if custom_schema_name is none -%}
        {{ target.schema }}
    {%- else -%}
        {{ custom_schema_name | trim }}
    {%- endif -%}
{%- endmacro %}
