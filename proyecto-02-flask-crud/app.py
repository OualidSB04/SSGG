# -*- coding: utf-8 -*-
"""
Proyecto 02 — CRUD con Flask + SQLite
=====================================
CRUD de clientes renderizado en el servidor. Sigue las convenciones del
repositorio (módulo sqlite3, row_factory, helper db()) PERO sin plantillas
Jinja ni url_for: el HTML se construye en Python y los enlaces son href
normales (/, /nuevo, /editar/1, ...).

Ejecutar:
    pip install flask
    python app.py
    -> http://127.0.0.1:5000
"""
from flask import Flask, request, redirect
import sqlite3, os, html

app = Flask(__name__)
DB = "clientes.db"


# ---------- Helper de base de datos (patrón del repo) ----------
def db(q, args=(), one=False):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.execute(q, args)
    con.commit()
    rows = cur.fetchall()
    cur.close()
    con.close()
    return (rows[0] if rows else None) if one else rows


# ---------- Creación de la tabla y datos de ejemplo ----------
def init_db():
    nueva = not os.path.exists(DB)
    db("""CREATE TABLE IF NOT EXISTS clientes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            apellidos TEXT,
            email TEXT,
            telefono TEXT,
            dni TEXT,
            fecha_nacimiento TEXT)""")
    if nueva:
        ejemplos = [
            ("Ada", "Lovelace", "ada@calc.io", "600111222", "12345678A", "1815-12-10"),
            ("Alan", "Turing", "alan@enigma.uk", "600333444", "87654321B", "1912-06-23"),
            ("Grace", "Hopper", "grace@navy.mil", "600555666", "11223344C", "1906-12-09"),
        ]
        for e in ejemplos:
            db("""INSERT INTO clientes(nombre,apellidos,email,telefono,dni,fecha_nacimiento)
                  VALUES(?,?,?,?,?,?)""", e)


def e(texto):
    """Escapa texto para evitar inyección de HTML."""
    return html.escape("" if texto is None else str(texto))


# ---------- Plantilla base (función, no fichero) ----------
def pagina(titulo, contenido):
    return f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(titulo)}</title>
  <style>
    :root{{
      --bg:hsl(220 15% 10%); --panel:hsl(220 20% 14%); --panel-2:hsl(220 18% 16%);
      --text:hsl(210 20% 98%); --muted:hsl(220 10% 70%); --accent:hsl(199 90% 56%);
      --accent-2:hsl(213 90% 62%); --danger:hsl(2 85% 62%); --warning:hsl(38 92% 58%);
      --ring:hsla(199,90%,56%,.35); --radius:14px; --border:1px solid hsl(220 18% 22%);
      --shadow:0 10px 30px rgba(0,0,0,.35);
      --font:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;
    }}
    @media (prefers-color-scheme:light){{
      :root{{--bg:hsl(210 20% 98%);--panel:#fff;--panel-2:hsl(210 20% 97%);
        --text:hsl(222 18% 16%);--muted:hsl(222 10% 40%);--accent:hsl(210 100% 52%);
        --accent-2:hsl(221 89% 63%);--ring:hsla(210,100%,52%,.32);
        --border:1px solid hsl(220 15% 88%);--shadow:0 10px 30px rgba(2,12,27,.08);}}
    }}
    *,*::before,*::after{{box-sizing:border-box;}}
    body{{margin:0;font-family:var(--font);color:var(--text);
      background:radial-gradient(1200px 600px at 10% -10%,rgba(255,255,255,.06),transparent 50%),var(--bg);
      padding:40px 20px 80px;}}
    .wrap{{width:min(980px,100%);margin-inline:auto;}}
    h1{{font-size:1.5rem;margin:0 0 4px;}}
    .sub{{color:var(--muted);margin:0 0 24px;font-size:.95rem;}}
    a{{color:var(--accent);}}
    .btn{{display:inline-block;padding:11px 18px;border:0;border-radius:12px;font-weight:700;
      color:#fff;cursor:pointer;text-decoration:none;
      background:linear-gradient(135deg,var(--accent),var(--accent-2));}}
    .btn:hover{{filter:brightness(1.07);}}
    .btn-sec{{display:inline-block;padding:8px 14px;border:var(--border);border-radius:10px;
      background:var(--panel);color:var(--text);text-decoration:none;font-weight:600;cursor:pointer;}}
    .btn-sec:hover{{border-color:var(--accent);}}
    .btn-del{{background:var(--danger);color:#fff;border:0;border-radius:8px;
      padding:8px 12px;font-weight:700;cursor:pointer;}}
    .btn-edit{{background:var(--warning);color:hsl(38 90% 12%);border-radius:8px;
      padding:8px 12px;font-weight:700;text-decoration:none;}}
    table{{border-collapse:separate;border-spacing:0;width:100%;background:var(--panel);
      border:var(--border);border-radius:var(--radius);overflow:hidden;box-shadow:var(--shadow);margin-top:16px;}}
    thead th{{text-align:left;background:var(--panel-2);padding:13px 14px;font-weight:800;}}
    tbody td{{padding:13px 14px;border-bottom:1px solid color-mix(in oklab,currentColor 12%,transparent);}}
    tbody tr:last-child td{{border-bottom:none;}}
    tbody tr:nth-child(odd){{background:color-mix(in oklab,var(--panel) 92%,black 8%);}}
    tbody tr:hover td{{background:color-mix(in oklab,var(--panel) 85%,var(--accent) 5%);}}
    .acciones{{display:flex;gap:8px;}}
    form.card{{background:var(--panel);border:var(--border);border-radius:var(--radius);
      box-shadow:var(--shadow);padding:24px;display:grid;gap:14px;max-width:560px;}}
    label{{display:grid;gap:6px;font-size:.85rem;color:var(--muted);font-weight:600;}}
    input{{padding:11px 14px;border-radius:10px;border:var(--border);
      background:var(--panel-2);color:var(--text);outline:none;font-size:1rem;}}
    input:focus{{border-color:var(--accent);box-shadow:0 0 0 6px var(--ring);}}
    .toolbar{{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-top:8px;}}
    .acciones-form{{display:flex;gap:10px;margin-top:6px;}}
  </style>
</head>
<body>
  <div class="wrap">
    {contenido}
  </div>
</body>
</html>"""


# ---------- READ: listado ----------
@app.route("/")
def index():
    filas = db("SELECT * FROM clientes ORDER BY apellidos, nombre")
    cuerpo = ""
    for r in filas:
        cuerpo += f"""<tr>
          <td>{r['id']}</td>
          <td>{e(r['nombre'])}</td>
          <td>{e(r['apellidos'])}</td>
          <td>{e(r['email'])}</td>
          <td>{e(r['telefono'])}</td>
          <td class="acciones">
            <a class="btn-edit" href="/editar/{r['id']}">Editar</a>
            <form method="post" action="/borrar/{r['id']}" style="margin:0"
                  onsubmit="return confirm('¿Eliminar este cliente?')">
              <button class="btn-del" type="submit">Borrar</button>
            </form>
          </td>
        </tr>"""
    if not filas:
        cuerpo = '<tr><td colspan="6" style="text-align:center;color:var(--muted);padding:30px">No hay clientes todavía.</td></tr>'

    contenido = f"""
      <h1>Gestión de Clientes</h1>
      <p class="sub">CRUD con Flask + SQLite · {len(filas)} registros</p>
      <div class="toolbar">
        <a class="btn" href="/nuevo">+ Nuevo cliente</a>
      </div>
      <table>
        <thead><tr><th>#</th><th>Nombre</th><th>Apellidos</th><th>Email</th><th>Teléfono</th><th>Acciones</th></tr></thead>
        <tbody>{cuerpo}</tbody>
      </table>"""
    return pagina("Clientes", contenido)


# ---------- CREATE ----------
@app.route("/nuevo", methods=["GET", "POST"])
def nuevo():
    if request.method == "POST":
        f = request.form
        db("""INSERT INTO clientes(nombre,apellidos,email,telefono,dni,fecha_nacimiento)
              VALUES(?,?,?,?,?,?)""",
           (f.get("nombre", ""), f.get("apellidos", ""), f.get("email", ""),
            f.get("telefono", ""), f.get("dni", ""), f.get("fecha_nacimiento", "")))
        return redirect("/")
    return pagina("Nuevo cliente", formulario("Nuevo cliente", "/nuevo", {}))


# ---------- UPDATE ----------
@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    if request.method == "POST":
        f = request.form
        db("""UPDATE clientes SET nombre=?, apellidos=?, email=?, telefono=?, dni=?, fecha_nacimiento=?
              WHERE id=?""",
           (f.get("nombre", ""), f.get("apellidos", ""), f.get("email", ""),
            f.get("telefono", ""), f.get("dni", ""), f.get("fecha_nacimiento", ""), id))
        return redirect("/")
    r = db("SELECT * FROM clientes WHERE id=?", (id,), one=True)
    if not r:
        return redirect("/")
    return pagina("Editar cliente", formulario("Editar cliente", f"/editar/{id}", dict(r)))


# ---------- DELETE ----------
@app.route("/borrar/<int:id>", methods=["POST"])
def borrar(id):
    db("DELETE FROM clientes WHERE id=?", (id,))
    return redirect("/")


# ---------- Formulario reutilizable (alta y edición) ----------
def formulario(titulo, accion, r):
    def campo(label, name, tipo="text"):
        return f"""<label>{e(label)}
          <input type="{tipo}" name="{name}" value="{e(r.get(name,''))}">
        </label>"""
    return f"""
      <h1>{e(titulo)}</h1>
      <p class="sub"><a href="/">&larr; Volver al listado</a></p>
      <form class="card" method="post" action="{accion}">
        {campo("Nombre", "nombre")}
        {campo("Apellidos", "apellidos")}
        {campo("Email", "email", "email")}
        {campo("Teléfono", "telefono")}
        {campo("DNI", "dni")}
        {campo("Fecha de nacimiento", "fecha_nacimiento", "date")}
        <div class="acciones-form">
          <button class="btn" type="submit">Guardar</button>
          <a class="btn-sec" href="/">Cancelar</a>
        </div>
      </form>"""


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
