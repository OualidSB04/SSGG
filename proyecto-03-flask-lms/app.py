# -*- coding: utf-8 -*-
"""
Proyecto 03 — LMS de administración (Flask + SQLite + Chart.js)
===============================================================
Sistema de gestión académica con:
  - Autenticación (login con contraseña hasheada, sesión, logout)
  - Panel (dashboard) con KPIs y gráfica Chart.js (matrículas por mes)
  - CRUD de varias entidades (alumnos, profesores, cursos, asignaturas)
  - Relación N:M (matrículas alumno-curso)

Estilo: HTML construido en Python, enlaces href normales, SIN url_for ni
plantillas Jinja. Chart.js se carga por CDN.

Ejecutar:
    pip install flask werkzeug
    python configurar.py     # crea la BD, datos de ejemplo y usuario admin
    python app.py            # arranca el servidor
    -> http://127.0.0.1:5000   (usuario: admin  /  contraseña: admin)
"""
from flask import Flask, request, redirect, session
import sqlite3, os, html
from werkzeug.security import check_password_hash
from functools import wraps
from datetime import datetime, timedelta

DB = "lms.db"
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "cambia-esto-en-produccion")


# ---------- DB helper ----------
def db(q, args=(), one=False):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    cur = con.execute(q, args)
    con.commit()
    rows = cur.fetchall()
    cur.close()
    con.close()
    return (rows[0] if rows else None) if one else rows


def e(t):
    return html.escape("" if t is None else str(t))


# ---------- Auth ----------
def login_required(view):
    @wraps(view)
    def wrapped(*a, **kw):
        if "user_id" not in session:
            return redirect("/login")
        return view(*a, **kw)
    return wrapped


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        u = request.form.get("username", "").strip()
        p = request.form.get("password", "")
        user = db("SELECT * FROM users WHERE username=?", (u,), one=True)
        if user and check_password_hash(user["password_hash"], p):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect("/")
        error = "Usuario o contraseña incorrectos."
    err_html = f'<p style="color:var(--danger);margin:0 0 12px">{e(error)}</p>' if error else ""
    contenido = f"""
      <div style="max-width:380px;margin:60px auto 0">
        <h1>Acceso</h1>
        <p class="sub">Introduce tus credenciales de administrador.</p>
        <form class="card" method="post" action="/login">
          {err_html}
          <label>Usuario <input name="username" autofocus></label>
          <label>Contraseña <input type="password" name="password"></label>
          <button class="btn" type="submit">Entrar</button>
          <p class="sub" style="margin:4px 0 0">Demo: admin / admin</p>
        </form>
      </div>"""
    return pagina("Acceso", contenido, navbar=False)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# ---------- Dashboard ----------
@app.route("/")
@login_required
def dashboard():
    kpis = {
        "Alumnos": db("SELECT COUNT(*) c FROM alumnos", one=True)["c"],
        "Profesores": db("SELECT COUNT(*) c FROM profesores", one=True)["c"],
        "Cursos": db("SELECT COUNT(*) c FROM cursos", one=True)["c"],
        "Asignaturas": db("SELECT COUNT(*) c FROM asignaturas", one=True)["c"],
        "Matrículas": db("SELECT COUNT(*) c FROM matriculas", one=True)["c"],
    }

    # Matrículas por mes (últimos 12 meses, normalizado)
    base = datetime.utcnow().replace(day=1)
    meses = []
    for i in range(11, -1, -1):
        y = base.year
        m = base.month - i
        while m <= 0:
            m += 12
            y -= 1
        meses.append(f"{y:04d}-{m:02d}")
    filas = db("""SELECT substr(fecha,1,7) ym, COUNT(*) c
                  FROM matriculas GROUP BY ym""")
    conteo = {r["ym"]: r["c"] for r in filas}
    datos = [conteo.get(m, 0) for m in meses]

    # Alumnos por curso (para una segunda gráfica)
    porcurso = db("""SELECT c.nombre nombre, COUNT(m.id) total
                     FROM cursos c LEFT JOIN matriculas m ON m.curso_id=c.id
                     GROUP BY c.id ORDER BY total DESC LIMIT 8""")
    curso_labels = [r["nombre"] for r in porcurso]
    curso_datos = [r["total"] for r in porcurso]

    tarjetas = ""
    for nombre, valor in kpis.items():
        tarjetas += f"""<div class="kpi">
            <div class="kpi-num">{valor}</div>
            <div class="kpi-lab">{e(nombre)}</div>
          </div>"""

    import json as _json
    contenido = f"""
      <h1>Panel de control</h1>
      <p class="sub">Resumen del sistema de gestión académica.</p>
      <div class="kpis">{tarjetas}</div>
      <div class="grid2">
        <div class="card">
          <h3 style="margin:0 0 12px">Matrículas por mes</h3>
          <canvas id="g1" height="180"></canvas>
        </div>
        <div class="card">
          <h3 style="margin:0 0 12px">Alumnos por curso</h3>
          <canvas id="g2" height="180"></canvas>
        </div>
      </div>
      <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
      <script>
        const acc = getComputedStyle(document.documentElement).getPropertyValue('--accent').trim();
        new Chart(document.getElementById('g1'), {{
          type:'line',
          data:{{ labels:{_json.dumps(meses)},
            datasets:[{{ label:'Matrículas', data:{_json.dumps(datos)},
              borderColor:acc, backgroundColor:'rgba(56,170,225,.15)', fill:true, tension:.3 }}] }},
          options:{{ plugins:{{legend:{{display:false}}}}, scales:{{y:{{beginAtZero:true}}}} }}
        }});
        new Chart(document.getElementById('g2'), {{
          type:'bar',
          data:{{ labels:{_json.dumps(curso_labels)},
            datasets:[{{ label:'Alumnos', data:{_json.dumps(curso_datos)}, backgroundColor:acc }}] }},
          options:{{ plugins:{{legend:{{display:false}}}}, scales:{{y:{{beginAtZero:true}}}} }}
        }});
      </script>"""
    return pagina("Panel", contenido)


# ---------- CRUD genérico para entidades simples ----------
# Configuración: tabla -> (etiqueta singular, etiqueta plural, [campos])
ENTIDADES = {
    "alumnos":     ("Alumno", "Alumnos", ["nombre", "apellidos", "email"]),
    "profesores":  ("Profesor", "Profesores", ["nombre", "apellidos", "email"]),
    "cursos":      ("Curso", "Cursos", ["nombre", "descripcion"]),
    "asignaturas": ("Asignatura", "Asignaturas", ["nombre", "descripcion"]),
}


@app.route("/admin/<tabla>")
@login_required
def listar(tabla):
    if tabla not in ENTIDADES:
        return redirect("/")
    sing, plur, campos = ENTIDADES[tabla]
    filas = db(f"SELECT * FROM {tabla} ORDER BY id DESC")
    th = "".join(f"<th>{e(c.capitalize())}</th>" for c in campos)
    cuerpo = ""
    for r in filas:
        tds = "".join(f"<td>{e(r[c])}</td>" for c in campos)
        cuerpo += f"""<tr><td>{r['id']}</td>{tds}
          <td class="acciones">
            <a class="btn-edit" href="/admin/{tabla}/editar/{r['id']}">Editar</a>
            <form method="post" action="/admin/{tabla}/borrar/{r['id']}" style="margin:0"
                  onsubmit="return confirm('¿Eliminar?')">
              <button class="btn-del" type="submit">Borrar</button>
            </form>
          </td></tr>"""
    if not filas:
        cuerpo = f'<tr><td colspan="{len(campos)+2}" style="text-align:center;color:var(--muted);padding:30px">Sin registros.</td></tr>'
    contenido = f"""
      <div class="toolbar"><h1>{e(plur)}</h1>
        <a class="btn" href="/admin/{tabla}/nuevo">+ Nuevo</a></div>
      <table><thead><tr><th>#</th>{th}<th>Acciones</th></tr></thead>
        <tbody>{cuerpo}</tbody></table>"""
    return pagina(plur, contenido)


@app.route("/admin/<tabla>/nuevo", methods=["GET", "POST"])
@login_required
def crear(tabla):
    if tabla not in ENTIDADES:
        return redirect("/")
    sing, plur, campos = ENTIDADES[tabla]
    if request.method == "POST":
        cols = ",".join(campos)
        ph = ",".join("?" * len(campos))
        vals = [request.form.get(c, "") for c in campos]
        db(f"INSERT INTO {tabla}({cols}) VALUES({ph})", vals)
        return redirect(f"/admin/{tabla}")
    return pagina(f"Nuevo {sing}", form_entidad(tabla, f"Nuevo {sing}", campos, {}))


@app.route("/admin/<tabla>/editar/<int:id>", methods=["GET", "POST"])
@login_required
def actualizar(tabla, id):
    if tabla not in ENTIDADES:
        return redirect("/")
    sing, plur, campos = ENTIDADES[tabla]
    if request.method == "POST":
        sets = ",".join(f"{c}=?" for c in campos)
        vals = [request.form.get(c, "") for c in campos] + [id]
        db(f"UPDATE {tabla} SET {sets} WHERE id=?", vals)
        return redirect(f"/admin/{tabla}")
    r = db(f"SELECT * FROM {tabla} WHERE id=?", (id,), one=True)
    if not r:
        return redirect(f"/admin/{tabla}")
    return pagina(f"Editar {sing}", form_entidad(tabla, f"Editar {sing}", campos, dict(r)))


@app.route("/admin/<tabla>/borrar/<int:id>", methods=["POST"])
@login_required
def eliminar(tabla, id):
    if tabla in ENTIDADES:
        db(f"DELETE FROM {tabla} WHERE id=?", (id,))
    return redirect(f"/admin/{tabla}")


def form_entidad(tabla, titulo, campos, r):
    inputs = ""
    for c in campos:
        tipo = "email" if c == "email" else "text"
        inputs += f"""<label>{e(c.capitalize())}
          <input type="{tipo}" name="{c}" value="{e(r.get(c,''))}"></label>"""
    return f"""
      <h1>{e(titulo)}</h1>
      <p class="sub"><a href="/admin/{tabla}">&larr; Volver</a></p>
      <form class="card" method="post">
        {inputs}
        <div class="acciones-form">
          <button class="btn" type="submit">Guardar</button>
          <a class="btn-sec" href="/admin/{tabla}">Cancelar</a>
        </div>
      </form>"""


# ---------- Matrículas (relación N:M) ----------
@app.route("/admin/matriculas", methods=["GET", "POST"])
@login_required
def matriculas():
    if request.method == "POST":
        a = request.form.get("alumno_id")
        c = request.form.get("curso_id")
        if a and c:
            db("INSERT INTO matriculas(alumno_id,curso_id,fecha) VALUES(?,?,?)",
               (a, c, datetime.utcnow().date().isoformat()))
        return redirect("/admin/matriculas")

    alumnos = db("SELECT * FROM alumnos ORDER BY apellidos")
    cursos = db("SELECT * FROM cursos ORDER BY nombre")
    filas = db("""SELECT m.id, m.fecha,
                    a.nombre||' '||a.apellidos alumno, c.nombre curso
                  FROM matriculas m
                  JOIN alumnos a ON a.id=m.alumno_id
                  JOIN cursos c ON c.id=m.curso_id
                  ORDER BY m.fecha DESC, m.id DESC""")
    op_a = "".join(f'<option value="{r["id"]}">{e(r["nombre"])} {e(r["apellidos"])}</option>' for r in alumnos)
    op_c = "".join(f'<option value="{r["id"]}">{e(r["nombre"])}</option>' for r in cursos)
    cuerpo = ""
    for r in filas:
        cuerpo += f"""<tr><td>{r['id']}</td><td>{e(r['alumno'])}</td>
          <td>{e(r['curso'])}</td><td>{e(r['fecha'])}</td>
          <td><form method="post" action="/admin/matriculas/borrar/{r['id']}" style="margin:0"
                onsubmit="return confirm('¿Eliminar matrícula?')">
              <button class="btn-del" type="submit">Borrar</button></form></td></tr>"""
    if not filas:
        cuerpo = '<tr><td colspan="5" style="text-align:center;color:var(--muted);padding:30px">Sin matrículas.</td></tr>'
    contenido = f"""
      <h1>Matrículas</h1>
      <p class="sub">Relación alumno ↔ curso (N:M).</p>
      <form class="card" method="post" style="max-width:none;grid-template-columns:1fr 1fr auto;display:grid;align-items:end">
        <label>Alumno <select name="alumno_id">{op_a}</select></label>
        <label>Curso <select name="curso_id">{op_c}</select></label>
        <button class="btn" type="submit">Matricular</button>
      </form>
      <table><thead><tr><th>#</th><th>Alumno</th><th>Curso</th><th>Fecha</th><th></th></tr></thead>
        <tbody>{cuerpo}</tbody></table>"""
    return pagina("Matrículas", contenido)


@app.route("/admin/matriculas/borrar/<int:id>", methods=["POST"])
@login_required
def borrar_matricula(id):
    db("DELETE FROM matriculas WHERE id=?", (id,))
    return redirect("/admin/matriculas")


# ---------- Plantilla base ----------
def pagina(titulo, contenido, navbar=True):
    nav = ""
    if navbar and "user_id" in session:
        nav = f"""<nav class="nav">
          <a class="brand" href="/">LMS Admin</a>
          <a href="/admin/alumnos">Alumnos</a>
          <a href="/admin/profesores">Profesores</a>
          <a href="/admin/cursos">Cursos</a>
          <a href="/admin/asignaturas">Asignaturas</a>
          <a href="/admin/matriculas">Matrículas</a>
          <span style="flex:1"></span>
          <span class="sub">{e(session.get('username',''))}</span>
          <a class="btn-sec" href="/logout">Salir</a>
        </nav>"""
    return f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(titulo)} · LMS</title>
  <style>
    :root{{
      --bg:hsl(220 15% 10%);--panel:hsl(220 20% 14%);--panel-2:hsl(220 18% 16%);
      --text:hsl(210 20% 98%);--muted:hsl(220 10% 70%);--accent:hsl(199 90% 56%);
      --accent-2:hsl(213 90% 62%);--danger:hsl(2 85% 62%);--warning:hsl(38 92% 58%);
      --ring:hsla(199,90%,56%,.35);--radius:14px;--border:1px solid hsl(220 18% 22%);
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
      background:radial-gradient(1200px 600px at 10% -10%,rgba(255,255,255,.06),transparent 50%),var(--bg);}}
    .nav{{display:flex;gap:16px;align-items:center;padding:14px 24px;
      background:var(--panel);border-bottom:var(--border);flex-wrap:wrap;}}
    .nav a{{color:var(--text);text-decoration:none;font-weight:600;font-size:.95rem;}}
    .nav a:hover{{color:var(--accent);}}
    .nav .brand{{font-weight:800;color:var(--accent);font-size:1.05rem;}}
    .wrap{{width:min(1040px,100%);margin:32px auto;padding:0 20px 60px;}}
    h1{{font-size:1.5rem;margin:0 0 4px;}}
    .sub{{color:var(--muted);margin:0 0 24px;font-size:.92rem;}}
    a{{color:var(--accent);}}
    .btn{{display:inline-block;padding:10px 18px;border:0;border-radius:12px;font-weight:700;
      color:#fff;cursor:pointer;text-decoration:none;
      background:linear-gradient(135deg,var(--accent),var(--accent-2));}}
    .btn:hover{{filter:brightness(1.07);}}
    .btn-sec{{display:inline-block;padding:8px 14px;border:var(--border);border-radius:10px;
      background:var(--panel);color:var(--text);text-decoration:none;font-weight:600;}}
    .btn-sec:hover{{border-color:var(--accent);}}
    .btn-del{{background:var(--danger);color:#fff;border:0;border-radius:8px;padding:8px 12px;font-weight:700;cursor:pointer;}}
    .btn-edit{{background:var(--warning);color:hsl(38 90% 12%);border-radius:8px;padding:8px 12px;font-weight:700;text-decoration:none;}}
    .toolbar{{display:flex;justify-content:space-between;align-items:center;gap:12px;}}
    table{{border-collapse:separate;border-spacing:0;width:100%;background:var(--panel);
      border:var(--border);border-radius:var(--radius);overflow:hidden;box-shadow:var(--shadow);margin-top:16px;}}
    thead th{{text-align:left;background:var(--panel-2);padding:13px 14px;font-weight:800;}}
    tbody td{{padding:13px 14px;border-bottom:1px solid color-mix(in oklab,currentColor 12%,transparent);}}
    tbody tr:last-child td{{border-bottom:none;}}
    tbody tr:nth-child(odd){{background:color-mix(in oklab,var(--panel) 92%,black 8%);}}
    .acciones{{display:flex;gap:8px;}}
    .card{{background:var(--panel);border:var(--border);border-radius:var(--radius);
      box-shadow:var(--shadow);padding:24px;display:grid;gap:14px;max-width:560px;}}
    label{{display:grid;gap:6px;font-size:.85rem;color:var(--muted);font-weight:600;}}
    input,select{{padding:11px 14px;border-radius:10px;border:var(--border);
      background:var(--panel-2);color:var(--text);outline:none;font-size:1rem;}}
    input:focus,select:focus{{border-color:var(--accent);box-shadow:0 0 0 6px var(--ring);}}
    .acciones-form{{display:flex;gap:10px;margin-top:6px;}}
    .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:14px;margin-bottom:24px;}}
    .kpi{{background:var(--panel);border:var(--border);border-radius:var(--radius);padding:20px;box-shadow:var(--shadow);}}
    .kpi-num{{font-size:2rem;font-weight:800;color:var(--accent);}}
    .kpi-lab{{color:var(--muted);font-size:.9rem;margin-top:2px;}}
    .grid2{{display:grid;grid-template-columns:1fr 1fr;gap:18px;}}
    @media (max-width:820px){{.grid2{{grid-template-columns:1fr;}}}}
  </style>
</head>
<body>
  {nav}
  <div class="wrap">{contenido}</div>
</body>
</html>"""


if __name__ == "__main__":
    if not os.path.exists(DB):
        print("⚠ Base de datos no encontrada. Ejecuta primero:  python configurar.py")
    app.run(debug=True)
