#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
agente_simple.py — IA agéntica básica con dos modelos
=====================================================
Lee una lista de tareas de un fichero (una por línea) y, para cada una:
  1) Usa un modelo general para EXPLICAR el concepto.
  2) Usa un modelo de código para dar un EJEMPLO de código.
Va guardando el resultado incrementalmente en resultado.md.

Es la base de la "IA agéntica": un bucle que encadena llamadas al modelo
y guarda el progreso, en lugar de una sola pregunta-respuesta.

Uso:
  python agente_simple.py tareas.txt
"""
import sys
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODELO_GENERAL = "qwen2.5:3b-instruct"
MODELO_CODIGO = "qwen2.5-coder:7b"


def llamar(modelo: str, prompt: str) -> str:
    try:
        r = requests.post(OLLAMA_URL, json={
            "model": modelo, "prompt": prompt, "stream": False,
        }, timeout=120)
        r.raise_for_status()
        return r.json().get("response", "").strip()
    except Exception as e:
        return f"[Error con {modelo}: {e}]"


def main():
    ruta = sys.argv[1] if len(sys.argv) > 1 else "tareas.txt"
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            tareas = [l.strip() for l in f if l.strip()]
    except FileNotFoundError:
        print(f"No se encuentra el fichero de tareas: {ruta}")
        sys.exit(1)

    print(f"Procesando {len(tareas)} tareas con dos modelos...\n")
    with open("resultado.md", "w", encoding="utf-8") as out:
        out.write("# Resultado del agente\n\n")
        for i, tarea in enumerate(tareas, 1):
            print(f"[{i}/{len(tareas)}] {tarea}")
            explicacion = llamar(MODELO_GENERAL, f"Explica brevemente en español qué es: {tarea}")
            ejemplo = llamar(MODELO_CODIGO, f"Pon un ejemplo de código breve de: {tarea}")

            out.write(f"## {tarea}\n\n")
            out.write(f"**Explicación:**\n\n{explicacion}\n\n")
            out.write(f"**Ejemplo de código:**\n\n{ejemplo}\n\n---\n\n")
            out.flush()  # guardado incremental: si se corta, no se pierde lo hecho
            print("   ✓ guardado en resultado.md")

    print("\n✓ Completado. Revisa resultado.md")


if __name__ == "__main__":
    main()
