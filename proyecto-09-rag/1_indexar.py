#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
1_indexar.py — Indexa documentos en ChromaDB (la parte "Retrieval" del RAG)
===========================================================================
Lee los .txt de la carpeta documentos/, los parte en párrafos, calcula un
embedding de cada uno con Ollama y los guarda en una base vectorial ChromaDB.

RAG = Retrieval-Augmented Generation:
  1) RETRIEVAL: buscar los fragmentos más parecidos a la pregunta (este script
     los indexa; 2_consultar.py los busca).
  2) GENERATION: pasarle esos fragmentos al modelo para que responda.

Requisitos:
  ollama pull nomic-embed-text   (modelo de embeddings)
  pip install chromadb requests

Uso:
  python 1_indexar.py
"""
import os
import re
import glob
import requests
import chromadb

OLLAMA_EMB = "http://localhost:11434/api/embeddings"
MODELO_EMB = "nomic-embed-text"
CARPETA_DOCS = "documentos"
DB_PATH = "chroma_db"
COLECCION = "documentos"


def embedding(texto: str) -> list:
    r = requests.post(OLLAMA_EMB, json={"model": MODELO_EMB, "prompt": texto}, timeout=60)
    r.raise_for_status()
    return r.json()["embedding"]


def main():
    ficheros = glob.glob(os.path.join(CARPETA_DOCS, "*.txt"))
    if not ficheros:
        print(f"No hay .txt en {CARPETA_DOCS}/")
        return

    client = chromadb.PersistentClient(path=DB_PATH)
    try:
        client.delete_collection(COLECCION)
    except Exception:
        pass
    col = client.get_or_create_collection(name=COLECCION)

    total = 0
    for ruta in ficheros:
        with open(ruta, "r", encoding="utf-8") as f:
            contenido = f.read()
        # partir en párrafos (líneas en blanco)
        parrafos = [p.strip() for p in re.split(r"\n\s*\n", contenido) if p.strip()]
        print(f"{os.path.basename(ruta)}: {len(parrafos)} párrafos")

        for i, p in enumerate(parrafos):
            try:
                emb = embedding(p)
            except Exception as e:
                print(f"  [Error embedding párrafo {i}: {e}]")
                return
            col.add(
                ids=[f"{os.path.basename(ruta)}_{i}"],
                documents=[p],
                embeddings=[emb],
                metadatas=[{"fuente": os.path.basename(ruta), "parrafo": i}],
            )
            total += 1

    print(f"\n✓ Indexados {total} párrafos en ChromaDB ({DB_PATH})")


if __name__ == "__main__":
    main()
