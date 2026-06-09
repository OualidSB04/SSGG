# Proyecto 07 — Entrenamiento / adaptación de un modelo de IA

Dos formas de "enseñar" cosas nuevas a un modelo, de menos a más potente:
1. **Modelfile de Ollama** (sin GPU): personaliza comportamiento con un system prompt.
2. **Fine-tuning LoRA/SFT** (con `transformers`+`peft`+`trl`): ajusta de verdad los pesos
   del modelo sobre un dataset de preguntas/respuestas.

## Ficheros
| Fichero | Qué es |
|---|---|
| `preguntas_respuestas.jsonl` | Dataset de 77 ejemplos `{question, answer}`. |
| `Modelfile` | Adaptación ligera vía Ollama (demo rápida del antes/después). |
| `entrenamiento.py` | Fine-tuning real LoRA/QLoRA. Detecta GPU/CPU automáticamente. |
| `inferencia.py` | Carga el modelo base + el adaptador entrenado y responde. |

## Opción A — Modelfile (rápida, sin GPU)
```bash
ollama create asistente-ssgg -f Modelfile
ollama run asistente-ssgg "¿Quién es Jose Vicente Carratala?"
```
Demuestra el **antes/después**: el modelo base no conoce el "carácter"; el
personalizado responde según el system prompt.

## Opción B — Fine-tuning LoRA (potente, ideal con GPU)
```bash
pip install -r requirements.txt

# Entrenar (CPU; lento pero funciona)
python entrenamiento.py \
  --model Qwen/Qwen2.5-3B-Instruct \
  --data preguntas_respuestas.jsonl \
  --output salida-qwen-qa \
  --epochs 1 --batch-size 1 --grad-accum 1 --max-length 256

# Entrenar (GPU; añade --use-4bit y más épocas)
python entrenamiento.py --model Qwen/Qwen2.5-3B-Instruct \
  --data preguntas_respuestas.jsonl --output salida-qwen-qa \
  --epochs 3 --batch-size 2 --grad-accum 8 --lr 2e-4 --use-4bit

# Inferir con el adaptador entrenado
python inferencia.py --base-model Qwen/Qwen2.5-3B-Instruct \
  --adapter salida-qwen-qa \
  --question "¿Quién es Jose Vicente Carratala en el contexto de este dataset?"
```

## Conceptos clave (para la defensa)
- **LoRA**: en vez de reentrenar todos los pesos, añade pequeñas matrices entrenables;
  mucho más barato en memoria. Se ve en `entrenamiento.py` (`LoraConfig`, `target_modules`).
- **QLoRA / 4-bit**: cuantiza el modelo base a 4 bits para que quepa en GPUs pequeñas
  (`BitsAndBytesConfig`, flag `--use-4bit`).
- **SFT (Supervised Fine-Tuning)**: se entrena con pares pregunta/respuesta usando
  `SFTTrainer` de `trl`, dándoles formato de chat (`build_messages`).
- **Antes/después**: comparar el modelo base con el adaptado responde a la pregunta
  típica de examen "¿cómo demuestras que el entrenamiento ha servido?".

## Origen en el repositorio
`008-IA en SSGG/001-Entrenamiento`.
