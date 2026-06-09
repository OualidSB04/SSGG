#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2_consultar.py — Pregunta con RAG (Retrieval + Generation)
==========================================================
  1) Calcula el embedding de la pregunta.
  2) Busca en ChromaDB los párrafos más parecidos (retrieval).
  3) Se los pasa como contexto a un modelo de Ollama para que responda
     basándose SOLO en ellos (generation).

Uso:
  python 2_consultar.py "¿Qué módulos tiene el ciclo DAW?"
"""
import sys
import requests
import chromadb

OLLAMA_EMB = "http://localhost:11434/api/embeddings"
OLLAMA_GEN = "http://localhost:11434/api/generate"
MODELO_EMB = "nomic-embed-text"
MODELO_GEN = "qwen2.5:3b-instruct"
DB_PATH = "chroma_db"
COLECCION = "documentos"
N_RESULTADOS = 4


def embedding(texto: str) -> list:
    r = requests.post(OLLAMA_EMB, json={"model": MODELO_EMB, "prompt": texto}, timeout=60)
    r.raise_for_status()
    return r.json()["embedding"]


def generar(prompt: str) -> str:
    r = requests.post(OLLAMA_GEN, json={"model": MODELO_GEN, "prompt": prompt, "stream": False}, timeout=120)
    r.raise_for_status()
    return r.json().get("response", "").strip()


def main():
    if len(sys.argv) < 2:
        print('Uso: python 2_consultar.py "tu pregunta"')
        sys.exit(1)
    pregunta = sys.argv[1]

    client = chromadb.PersistentClient(path=DB_PATH)
    try:
        col = client.get_collection(COLECCION)
    except Exception:
        print("No hay índice. Ejecuta primero: python 1_indexar.py")
        sys.exit(1)

    # 1) RETRIEVAL: buscar párrafos parecidos
    emb = embedding(pregunta)
    res = col.query(query_embeddings=[emb], n_results=N_RESULTADOS)
    fragmentos = res["documents"][0]

    print("=== Fragmentos recuperados ===")
    for i, f in enumerate(fragmentos, 1):
        print(f"  [{i}] {f[:80]}...")

    # 2) GENERATION: responder usando solo esos fragmentos
    contexto = "\n\n".join(f"- {f}" for f in fragmentos)
    prompt = f"""Responde a la pregunta usando ÚNICAMENTE la siguiente información.
Si la respuesta no está en el contexto, di que no lo sabes.

Contexto:
{contexto}

Pregunta: {pregunta}

Respuesta:"""

    print("\n=== Respuesta (RAG) ===")
    print(generar(prompt))


if __name__ == "__main__":
    main()
