#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
0_demo_embeddings.py — Qué es un embedding (demo sencilla, sin ChromaDB)
========================================================================
Calcula el embedding (vector) de varias palabras y mide su "distancia".
Sirve para entender la idea base del RAG: textos parecidos -> vectores
cercanos. Palabras como 'gato' y 'perro' están más cerca entre sí que de
'camión'.

Uso:  python 0_demo_embeddings.py
"""
import requests

OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODELO = "nomic-embed-text"


def embedding(texto):
    r = requests.post(OLLAMA_URL, json={"model": MODELO, "prompt": texto}, timeout=60)
    r.raise_for_status()
    return r.json()["embedding"]


def distancia_l1(a, b):
    return sum(abs(x - y) for x, y in zip(a, b))


def main():
    palabras = ["gato", "perro", "camión"]
    try:
        embs = {p: embedding(p) for p in palabras}
    except Exception as e:
        print(f"[Error: {e}] ¿Está Ollama corriendo y descargado nomic-embed-text?")
        return

    print("Distancias (menor = más parecido):\n")
    for a, b in [("gato", "perro"), ("gato", "camión"), ("perro", "camión")]:
        d = distancia_l1(embs[a], embs[b])
        print(f"  {a:8} ↔ {b:8} : {d:.4f}")
    print("\n'gato' y 'perro' deberían estar más cerca que 'gato' y 'camión'.")


if __name__ == "__main__":
    main()
