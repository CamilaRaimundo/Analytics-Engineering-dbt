-- Taxa de recompra pela pessoa, e não pelo customer_id.
--
-- Pela chave errada a recompra da Olist sai perto de zero, e alguém poderia
-- cancelar um programa de fidelidade com base nesse número.
select
    count(*)                                              as pessoas,
    count(*) filter (where recorrente)                    as pessoas_recorrentes,
    round(100.0 * count(*) filter (where recorrente) / nullif(count(*), 0), 2)
                                                          as taxa_de_recompra_pct
from {{ ref('dim_clientes') }}
where pedidos_entregues > 0
