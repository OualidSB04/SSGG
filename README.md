# Proyectos — Sistemas de Gestión Empresarial (SSGG)

Nueve proyectos ejecutables basados en el repositorio
`jocarsa/sistemasdegestionempresarial`, cubriendo todas las unidades con código:
fundamentos web, Flask, SQL, el sistema SSGG en PHP, e inteligencia artificial.

Cada carpeta tiene su propio `README.md` con instrucciones y un mapa
"concepto → fichero" pensado para la defensa del examen.

## Índice de proyectos

| # | Carpeta | Stack | Qué demuestra |
|---|---------|-------|---------------|
| 01 | `proyecto-01-js-crud` | HTML/CSS/JS | CRUD en el navegador: POO, DOM, arrays, JSON |
| 02 | `proyecto-02-flask-crud` | Python/Flask/SQLite | CRUD servidor (sin url_for, href normales) |
| 03 | `proyecto-03-flask-lms` | Flask/SQLite/Chart.js | Login, dashboard con gráficas, CRUD, N:M |
| 04 | `proyecto-04-sql` | SQLite (+MySQL ref.) | DDL, FK, JOINs, vistas, usuarios |
| 05 | `proyecto-05-php-ssgg` | PHP/PDO/SQLite | **El sistema central**: front-controller, CRUD por metadatos, módulos en BD, APIs |
| 06 | `proyecto-06-ollama-cliente` | Python/PHP + Ollama | Cliente de IA local, comparación de modelos, agente |
| 07 | `proyecto-07-entrenamiento-ia` | transformers/peft/trl + Ollama | Modelfile y fine-tuning LoRA (antes/después) |
| 08 | `proyecto-08-mcp-sql` | PHP/JS + Ollama | Lenguaje natural → SQL, con validación SELECT-only |
| 09 | `proyecto-09-rag` | Python/ChromaDB + Ollama | RAG: responder con tus documentos |

## Stack común (convenciones del repo)
- **SQLite** en todo (PDO en PHP, módulo `sqlite3` en Python).
- **Chart.js** por CDN para gráficas.
- **Ollama** para toda la IA local (modelo base recomendado: `qwen2.5:3b-instruct`).
- Sin frameworks de frontend.

## Qué necesita cada proyecto para ejecutarse
- **01**: nada, abre el `index.html`.
- **02, 03**: `pip install flask` (03 además `werkzeug`).
- **04**: `sqlite3` o Python (incluye `run.py`).
- **05, 08**: **PHP** con PDO SQLite (`php -S localhost:8000`).
- **06, 07, 09**: **Ollama** instalado y corriendo, con los modelos descargados
  (`ollama pull ...`, indicado en cada README). 07 además `pip install -r requirements.txt`.

## Nota de validación honesta
Los proyectos **01–05 se han ejecutado y probado de principio a fin**. El proyecto 05
se corrió con **PHP 8.3** (login, módulos, dashboard, las tres vistas, CRUD completo y
ambas APIs con pruebas de inyección y rollback); durante esa auditoría se corrigieron
varios bugs reales (headers-already-sent en el login, logout en blanco, el saneador que
bloqueaba datos legítimos, dependencia oculta de mbstring, ruta de BD relativa que
rompía las APIs, y más — detallados en `proyecto-05-php-ssgg/README.md`).
Los proyectos de IA (06–09) tienen su sintaxis validada; requieren **Ollama** en local
para ejecutarse, así que pruébalos con Ollama antes del examen.

## Origen
Repositorio base: `jocarsa/sistemasdegestionempresarial` (GitHub).
