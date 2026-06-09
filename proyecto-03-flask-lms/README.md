# Proyecto 03 — LMS de administración (Flask + SQLite + Chart.js)

Sistema de gestión académica: autenticación, panel con KPIs y gráficas, CRUD de varias
entidades y una relación N:M (matrículas). Estilo **sin `url_for` ni plantillas Jinja**:
HTML en Python, enlaces `href` normales. Chart.js por CDN.

## Cómo ejecutarlo
```bash
pip install -r requirements.txt
python configurar.py    # crea BD + datos de ejemplo + usuario admin/admin
python app.py
# -> http://127.0.0.1:5000   (usuario: admin  /  contraseña: admin)
```

## Qué incluye
- **Autenticación**: login con contraseña **hasheada** (`werkzeug.security`), sesión y logout.
  Las rutas protegidas usan el decorador `@login_required`.
- **Dashboard**: 5 KPIs + 2 gráficas Chart.js (matrículas por mes en línea, alumnos por curso en barras).
- **CRUD genérico**: una sola pareja de rutas sirve alumnos, profesores, cursos y asignaturas
  (configurado en el diccionario `ENTIDADES`).
- **Relación N:M**: matrículas que enlazan alumnos y cursos con `JOIN` y claves foráneas.

## Mapa concepto → código (defensa)
| Concepto | Dónde |
|---|---|
| Login / hash de contraseña | `login()` + `check_password_hash` |
| Protección de rutas | decorador `login_required` |
| Sesión | `session["user_id"]` |
| KPIs (agregados COUNT) | `dashboard()` |
| Gráficas | bloque `<script>` con Chart.js en `dashboard()` |
| CRUD reutilizable | `ENTIDADES` + `listar/crear/actualizar/eliminar` |
| Claves foráneas / N:M | `matriculas` + `PRAGMA foreign_keys=ON` + `JOIN` |
| Esquema y semilla | `configurar.py` |

## Nota de diseño defendible
El LMS original del repositorio usa plantillas Jinja y `url_for`. Aquí se mantiene la misma
funcionalidad pero con HTML generado en Python y enlaces fijos, por decisión de estilo.
El texto del usuario se escapa con `html.escape` para suplir el autoescapado de Jinja.

## Origen en el repositorio
`001-Identificación de sistemas ERP-CRM/101-Ejercicio final de unidad/jocarsa_lms_admin`.
