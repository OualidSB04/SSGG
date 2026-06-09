#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Proyecto 06 — Cliente de Ollama (Python)
=========================================
Conexión a un modelo de lenguaje local servido por Ollama. Incluye:
  - Llamada sencilla (un prompt -> una respuesta)
  - Modo interactivo (chat por terminal)
  - Comparación de varios modelos sobre el mismo prompt, midiendo tiempo

Requisitos:
  1) Tener Ollama instalado y corriendo:  https://ollama.com
  2) Descargar al menos un modelo:        ollama pull qwen2.5:3b-instruct
  3) pip install requests

Uso:
  python cliente.py                          # modo interactivo
  python cliente.py "¿Qué es un ERP?"        # una sola pregunta
  python cliente.py --comparar "Explica SQL" # compara varios modelos
"""
import sys
import time
import argparse
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"

# Modelo por defecto. Justificación de la elección en README.md:
# qwen2.5:3b-instruct es pequeño (corre en CPU/portátil), rápido, y
# responde bien en español, lo que lo hace ideal para clase.
MODELO_POR_DEFECTO = "qwen2.5:3b-instruct"

# Modelos a comparar (deben estar descargados con `ollama pull`)
MODELOS_COMPARACION = [
    "qwen2.5:3b-instruct",
    "phi4-mini:latest",
    "llama3.2:3b",
]


def preguntar(prompt: str, modelo: str = MODELO_POR_DEFECTO) -> dict:
    """Envía un prompt a Ollama y devuelve la respuesta + tiempo."""
    inicio = time.time()
    try:
        r = requests.post(OLLAMA_URL, json={
            "model": modelo,
            "prompt": prompt,
            "stream": False,
        }, timeout=120)
        r.raise_for_status()
        data = r.json()
        return {
            "ok": True,
            "respuesta": data.get("response", "").strip(),
            "segundos": round(time.time() - inicio, 2),
        }
    except requests.exceptions.ConnectionError:
        return {"ok": False, "error": "No se puede conectar con Ollama. ¿Está corriendo? (ollama serve)"}
    except requests.exceptions.HTTPError as e:
        return {"ok": False, "error": f"Error HTTP: {e}. ¿Has descargado el modelo '{modelo}'?"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def modo_interactivo():
    """Chat por terminal: escribe, Enter, lee la respuesta. 'salir' para terminar."""
    print(f"Chat con Ollama (modelo: {MODELO_POR_DEFECTO}). Escribe 'salir' para terminar.\n")
    while True:
        try:
            prompt = input("Tú> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n¡Hasta luego!")
            break
        if prompt.lower() in ("salir", "exit", "quit", ""):
            print("¡Hasta luego!")
            break
        res = preguntar(prompt)
        if res["ok"]:
            print(f"IA> {res['respuesta']}  ({res['segundos']}s)\n")
        else:
            print(f"[Error] {res['error']}\n")


def comparar_modelos(prompt: str):
    """Lanza el mismo prompt contra varios modelos y compara tiempo/respuesta."""
    print(f"Comparando modelos con el prompt:\n  \"{prompt}\"\n")
    print(f"{'Modelo':<26} {'Tiempo':>8}   Respuesta (recortada)")
    print("-" * 80)
    for modelo in MODELOS_COMPARACION:
        res = preguntar(prompt, modelo)
        if res["ok"]:
            recorte = res["respuesta"].replace("\n", " ")[:50]
            print(f"{modelo:<26} {res['segundos']:>7}s   {recorte}...")
        else:
            print(f"{modelo:<26} {'—':>8}   [No disponible: {res['error'][:40]}]")
    print("-" * 80)
    print("Nota: un modelo no disponible es uno que no has descargado con 'ollama pull'.")


def main():
    parser = argparse.ArgumentParser(description="Cliente de Ollama")
    parser.add_argument("prompt", nargs="?", help="Pregunta directa (si se omite, modo interactivo)")
    parser.add_argument("--comparar", metavar="PROMPT", help="Compara varios modelos con este prompt")
    parser.add_argument("--modelo", default=MODELO_POR_DEFECTO, help="Modelo a usar")
    args = parser.parse_args()

    if args.comparar:
        comparar_modelos(args.comparar)
    elif args.prompt:
        res = preguntar(args.prompt, args.modelo)
        if res["ok"]:
            print(res["respuesta"])
            print(f"\n[{res['segundos']}s con {args.modelo}]")
        else:
            print(f"[Error] {res['error']}")
            sys.exit(1)
    else:
        modo_interactivo()


if __name__ == "__main__":
    main()
