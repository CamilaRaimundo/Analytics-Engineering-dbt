{#
  Confere que a tabela tem uma linha para cada chave da origem.

  JOIN errado não dá erro: devolve menos linhas. Este teste mede a cobertura
  da junção e falha quando alguma chave da origem sumiu no caminho.
#}
{% test cobre_toda_a_origem(model, column_name, origem, coluna_da_origem) %}
select o.{{ coluna_da_origem }}
from {{ origem }} as o
left join {{ model }} as m
    on m.{{ column_name }} = o.{{ coluna_da_origem }}
where m.{{ column_name }} is null
{% endtest %}
