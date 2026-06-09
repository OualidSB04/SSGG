# Proyecto 02 — CRUD con Flask + SQLite

CRUD de clientes renderizado en el servidor con Flask y SQLite. Sigue las convenciones
del repositorio (módulo `sqlite3`, `row_factory`, helper `db()`), pero **sin plantillas
Jinja ni `url_for`**: el HTML se construye en Python y los enlaces son `href` normales.

## Cómo ejecutarlo
```bash
pip install -r requirements.txt
python app.py
# -> http://127.0.0.1:5000
```
La base de datos `clientes.db` se crea sola con 3 clientes de ejemplo.

## Rutas (todas con href normal, sin url_for)
| Ruta | Método | Función |
|---|---|---|
| `/` | GET | Listado (READ) |
| `/nuevo` | GET/POST | Alta (CREATE) |
| `/editar/<id>` | GET/POST | Edición (UPDATE) |
| `/borrar/<id>` | POST | Borrado (DELETE) |

## Mapa concepto → código (defensa)
- **Conexión y consultas**: helper `db()` con `sqlite3.connect` + `row_factory`.
- **Consultas parametrizadas** (anti-inyección SQL): siempre `?` y tupla de argumentos.
- **CREATE/READ/UPDATE/DELETE**: una ruta por operación.
- **Plantilla sin Jinja**: función `pagina()` devuelve el HTML; `formulario()` se reutiliza en alta y edición.
- **Seguridad de salida**: `e()` escapa el texto del usuario con `html.escape`.

## Origen en el repositorio
`001-Identificación de sistemas ERP-CRM/007`, `/008` (app3.py), `/009`.
