-- Calendário contínuo, sem buraco, do primeiro ao último pedido.
--
-- O Power BI só faz inteligência de tempo com tabela de datas contínua. Um
-- dia sem pedido que falte aqui faz a comparação com o ano anterior devolver
-- vazio sem avisar.
with limites as (
    select
        cast(min(comprado_em) as date) as inicio,
        cast(max(comprado_em) as date) as fim
    from {{ ref('stg_olist__pedidos') }}
),

dias as (
    select cast(unnest(generate_series(inicio, fim, interval 1 day)) as date) as data
    from limites
)

select
    data,
    cast(extract(year from data) as integer)       as ano,
    cast(extract(month from data) as integer)      as mes,
    strftime(data, '%Y-%m')                        as ano_mes,
    cast(extract(quarter from data) as integer)    as trimestre,
    cast(extract(isodow from data) as integer)     as dia_da_semana,
    extract(isodow from data) in (6, 7)            as fim_de_semana
from dias
