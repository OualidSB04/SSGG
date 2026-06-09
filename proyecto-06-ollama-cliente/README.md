# Proyecto 06 — Cliente de Ollama (IA local)

Conexión a un modelo de lenguaje **local** servido por Ollama, desde Python y PHP.
Incluye comparación de modelos y un pequeño agente que encadena llamadas.

## Requisitos previos (IMPORTANTE)
1. Instalar **Ollama**: https://ollama.com
2. Arrancarlo: `ollama serve` (suele arrancar solo tras instalar)
3. Descargar el modelo: `ollama pull qwen2.5:3b-instruct`
4. `pip install requests`

## Ficheros
| Fichero | Qué hace |
|---|---|
| `cliente.py` | Cliente Python: pregunta directa, modo interactivo y comparación de modelos. |
| `cliente.php` | Mismo cliente en PHP (CLI o web con cURL). |
| `agente_simple.py` | Agente que recorre `tareas.txt` y, por cada tarea, pide explicación + ejemplo de código a **dos modelos distintos**, guardando en `resultado.md`. |
| `tareas.txt` | Lista de conceptos de ejemplo. |

## Uso
```bash
python cliente.py                          # chat por terminal
python cliente.py "¿Qué es un ERP?"        # una pregunta
python cliente.py --comparar "Explica SQL" # compara qwen / phi / llama y mide tiempos
php cliente.php "¿Qué es un CRM?"           # versión PHP
python agente_simple.py tareas.txt         # agente con dos modelos
```

## Por qué qwen2.5:3b-instruct (para la defensa)
Es **pequeño** (≈2 GB, corre en CPU/portátil sin GPU), **rápido**, e **instruct**
(entrenado para seguir instrucciones), y responde bien en **español**. Modelos
mayores (7B+) dan mejores respuestas pero necesitan más memoria y son más lentos;
para clase, el 3B es el mejor equilibrio. El script `--comparar` permite enseñar
esa diferencia de tiempo/calidad en vivo.

## Origen en el repositorio
`008-IA en SSGG/002-Repaso` (clientes Python/PHP) y `/004-IA agentica` (el agente).
