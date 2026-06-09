# Proyecto 09 — RAG: respuestas basadas en tus documentos

RAG (*Retrieval-Augmented Generation*) hace que el modelo responda usando **tus
documentos** en vez de solo lo que aprendió. Dos fases: **recuperar** los fragmentos
relevantes (búsqueda por similitud vectorial con ChromaDB) y **generar** la respuesta
a partir de ellos con Ollama.

## Requisitos
1. **Ollama** corriendo: https://ollama.com
2. Modelo de embeddings: `ollama pull nomic-embed-text`
3. Modelo de generación: `ollama pull qwen2.5:3b-instruct`
4. `pip install -r requirements.txt`

## Cómo ejecutarlo (en orden)
```bash
# (opcional) entender qué es un embedding:
python 0_demo_embeddings.py

# 1) Indexar los documentos de documentos/ en ChromaDB
python 1_indexar.py

# 2) Preguntar; recupera fragmentos y responde con ellos
python 2_consultar.py "¿Qué módulos tiene el ciclo DAW?"
```

## Ficheros
| Fichero | Fase | Qué hace |
|---|---|---|
| `0_demo_embeddings.py` | — | Muestra que textos parecidos tienen vectores cercanos (distancia L1). |
| `1_indexar.py` | Retrieval (preparación) | Parte los `.txt` en párrafos, calcula embeddings y los guarda en ChromaDB. |
| `2_consultar.py` | Retrieval + Generation | Busca los párrafos más parecidos a la pregunta y se los pasa al modelo. |
| `documentos/ciclos.txt` | datos | Corpus de ejemplo (ciclos formativos DAW/DAM/ASIR/SMR). |

## Conceptos clave (para la defensa)
- **Embedding**: convertir texto en un vector numérico que captura su significado.
  Textos parecidos → vectores cercanos (lo demuestra `0_demo_embeddings.py`).
- **Base vectorial (ChromaDB)**: almacena los vectores y permite buscar los `n` más
  parecidos a la pregunta muy rápido.
- **Retrieval + Generation**: primero se **recuperan** fragmentos relevantes, luego el
  prompt de `2_consultar.py` obliga al modelo a responder **solo** con ese contexto
  ("si no está en el contexto, di que no lo sabes") → menos invención.
- Para añadir conocimiento, basta con poner más `.txt` en `documentos/` y reindexar;
  no hay que reentrenar el modelo (diferencia clave con el Proyecto 07).

## Origen en el repositorio
`008-IA en SSGG/005-RAG` y `/006-RAG mas IA`.
