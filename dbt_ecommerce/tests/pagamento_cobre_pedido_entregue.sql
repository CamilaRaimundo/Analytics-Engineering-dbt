{{ config(severity='warn') }}

-- Pedido entregue sem pagamento registrado, ou com pagamento menor que o
-- valor dos itens em mais de um real. Na Olist real isso acontece com
-- voucher e com dado faltante, por isso é aviso e não erro: o teste existe
-- para a diferença aparecer no log, e não para bloquear a carga.
select pedido_id, valor_total, valor_pago
from {{ ref('fct_pedidos') }}
where entregue
  and valor_pago + 1 < valor_total
