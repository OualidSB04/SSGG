-- ============================================================
-- fix_vistas.sql — corrige 4 vistas rotas del export original
-- ============================================================
-- En la base de datos del repositorio, estas vistas referencian
-- columnas que no existen en la tabla `facturas`:
--   - usan f.fecha       -> la columna real es f.fecha_emision
--   - usan f.cliente_id  -> facturas NO tiene cliente_id; el cliente
--                           se obtiene a traves de pedidos:
--                           factura -> pedido -> cliente
-- Este script las vuelve a crear correctamente.
--
-- Aplicar:  sqlite3 db/empresa.db < db/fix_vistas.sql
-- (configurar.php lo aplica automaticamente)
-- ============================================================

DROP VIEW IF EXISTS v_ventas_por_dia;
CREATE VIEW v_ventas_por_dia AS
SELECT
  date(f.fecha_emision) AS dia,
  COUNT(*)              AS num_facturas,
  SUM(f.total)          AS total_ventas
FROM facturas f
GROUP BY date(f.fecha_emision)
ORDER BY dia;

DROP VIEW IF EXISTS v_ventas_por_mes;
CREATE VIEW v_ventas_por_mes AS
SELECT
  substr(f.fecha_emision, 1, 7) AS mes,
  COUNT(*)                      AS num_facturas,
  SUM(f.total)                  AS total_ventas
FROM facturas f
GROUP BY substr(f.fecha_emision, 1, 7)
ORDER BY mes;

DROP VIEW IF EXISTS v_top_clientes;
CREATE VIEW v_top_clientes AS
SELECT
  c.id AS cliente_id,
  COALESCE(c.nombre || ' ' || c.apellidos, c.nombre) AS cliente,
  COUNT(f.id)  AS num_facturas,
  SUM(f.total) AS total_facturado
FROM clientes c
JOIN pedidos  p ON p.cliente_id = c.id
JOIN facturas f ON f.pedido_id  = p.id
GROUP BY c.id
ORDER BY total_facturado DESC;

DROP VIEW IF EXISTS v_facturas_pendientes;
CREATE VIEW v_facturas_pendientes AS
SELECT
  f.id AS factura_id,
  p.cliente_id,
  f.fecha_emision AS fecha,
  f.total,
  COALESCE((SELECT SUM(importe) FROM cobros WHERE factura_id=f.id), 0) AS cobrado,
  (f.total - COALESCE((SELECT SUM(importe) FROM cobros WHERE factura_id=f.id), 0)) AS pendiente
FROM facturas f
JOIN pedidos p ON p.id = f.pedido_id
WHERE (f.total - COALESCE((SELECT SUM(importe) FROM cobros WHERE factura_id=f.id), 0)) > 0.00001;
