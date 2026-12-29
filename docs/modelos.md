# Modelos para Blue Team y Red Team

[Volver al inicio](../README.md)

Selección orientativa según la memoria de la GPU. Datos comprobados en Hugging Face el 29 de diciembre de 2026. Figurar en esta lista no exime de aplicar los siete [controles](controles.md).

## Selección por VRAM

| VRAM | Blue Team, especializado | Red Team, especializado | General, para ambos equipos |
|---|---|---|---|
| 10 GB | Foundation-Sec-8B-Reasoning Q4_K_M (4,9 GB) | RedSage-K Q4_K_M (5 GB, estimado) | Gemma 4 12B QAT Q4_0 (7,0 GB) |
| 12 GB | Foundation-Sec-8B-Reasoning Q8_0 (8,5 GB) | RedSage-K Q8_0 (8,7 GB, estimado) | Gemma 4 12B QAT Q4_0, con más contexto |
| 16 GB | Foundation-Sec-8B-Reasoning Q8_0, con más contexto | RedSage-K Q8_0, con más contexto | gpt-oss-20b MXFP4 (12,1 GB) |
| 24 GB | RISTA-Gemma-4-26B-A4B Q4_K_M (17 GB, estimado) | RedSage-K Q8_0, sin opción mayor verificada | Qwen3.8-27B Q4_K_M (19,4 GB) |
| 32 GB | RISTA-Gemma-4-26B-A4B Q4_K_M, con más contexto | RedSage-K Q8_0, sin opción mayor verificada | Qwen3.8-27B Q8_0 (28,6 GB) |

Las cifras indican el tamaño del archivo. El contexto y el entorno gráfico ocupan memoria adicional. Las combinaciones no se han probado en cada GPU. Si falta memoria, reducir el contexto con `-c 4096`.

## Modelos especializados

| Modelo | Uso principal | Desarrollador | Licencia | GGUF del desarrollador |
|---|---|---|---|---|
| [Foundation-Sec-8B-Reasoning](https://huggingface.co/fdtn-ai/Foundation-Sec-8B-Reasoning) | Triaje, resumen de casos, correspondencia con ATT&CK y priorización de vulnerabilidades | Cisco Foundation AI | Llama 3.1 Community y Apache 2.0 | Sí: [Q4_K_M](https://huggingface.co/fdtn-ai/Foundation-Sec-8B-Reasoning-Q4_K_M-GGUF) y [Q8_0](https://huggingface.co/fdtn-ai/Foundation-Sec-8B-Reasoning-Q8_0-GGUF) |
| [RISTA-Gemma-4-26B-A4B](https://huggingface.co/RISys-Lab/RISTA-Gemma-4-26B-A4B) | Inteligencia de amenazas, ATT&CK, CVSS y reglas Sigma | RISys-Lab, Universidad Khalifa | Apache 2.0 | No |
| [RedSage-K-SFT-GRPO](https://huggingface.co/RISys-Lab/RedSage-K-SFT-GRPO) (8B) | Traducción de instrucciones a comandos de Kali | RISys-Lab, Universidad Khalifa | Apache 2.0 | No |
| [DeepHat-V1-7B](https://huggingface.co/DeepHat/DeepHat-V1-7B) | Seguridad ofensiva y defensiva, y DevOps. Alternativa a RedSage-K | Kindo | Apache 2.0 | No |

## Modelos generales

| Modelo | Desarrollador | Licencia | Origen del GGUF |
|---|---|---|---|
| [Gemma 4 12B QAT](https://huggingface.co/google/gemma-4-12B-it-qat-q4_0-gguf) | Google | Apache 2.0 | Google |
| [gpt-oss-20b](https://huggingface.co/openai/gpt-oss-20b) | OpenAI | Apache 2.0 | [ggml-org](https://huggingface.co/ggml-org/gpt-oss-20b-GGUF) |
| [Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B) | Alibaba | Apache 2.0 | [ggml-org](https://huggingface.co/ggml-org/Qwen3.8-27B-GGUF) |

ggml-org es la organización que mantiene llama.cpp. Sus archivos son conversiones de terceros y requieren el control LLM-05.

## Criterios de elección

- **Un modelo especializado no siempre es mejor.** Los especializados de esta lista son en su mayoría de 7B u 8B. Con 16 GB o más, conviene comparar su resultado con el de un modelo general mayor sobre casos propios.
- **Tareas adecuadas para un especializado:** clasificación, resumen, correspondencia con ATT&CK y consultas técnicas breves.
- **Tareas adecuadas para uno general:** análisis largos, programación, uso de herramientas y trabajo en español. Las fichas de los cuatro modelos especializados solo declaran el inglés.

## Límites de uso

- **Blue Team.** Cisco excluye de los usos previstos de Foundation-Sec las decisiones de seguridad autónomas sin revisión humana.
- **Red Team.** Usar solo en sistemas propios o con autorización escrita. RedSage-K acertó el comando exacto en el 32,2 % de los casos de su [propia evaluación](https://huggingface.co/RISys-Lab/RedSage-K-SFT-GRPO) sin restricciones. Todo comando debe revisarse antes de ejecutarlo.

## Modelos excluidos

Hugging Face aloja numerosas variantes de "ciberseguridad", "red team" o "sin restricciones". Se excluyen las publicadas por cuentas cuyo autor no se pudo verificar, conforme al control LLM-01. El caso Agent Takeout usaba precisamente un modelo falso etiquetado como "Uncensored".

Qwen4-35B-A3B también queda fuera por ahora. Su GGUF está dividido en varios archivos, y `ejecutar-aislado.sh` solo admite uno.

## Convertir un modelo sin GGUF oficial

RISTA, RedSage-K y DeepHat se publican en safetensors. Existen conversiones de terceros, pero hacerla desde el original evita añadir otro intermediario.

1. Descargar solo los pesos y la configuración, sin archivos `.bin` ni `.py`:

   ```bash
   hf download RISys-Lab/RedSage-K-SFT-GRPO --revision COMMIT --local-dir origen \
     --include "*.safetensors" --include "*.json" --include "*.jinja" --include "*.txt"
   hf cache verify RISys-Lab/RedSage-K-SFT-GRPO --revision COMMIT --local-dir origen
   ```

2. Convertir y cuantizar sin red. La imagen `full` incluye ambas herramientas:

   ```bash
   mkdir -p modelos
   aislado=(docker run --rm --network none --cap-drop ALL --security-opt no-new-privileges
     --user "$(id -u):$(id -g)" --env HOME=/tmp
     --volume "$PWD/origen:/origen:ro" --volume "$PWD/modelos:/modelos"
     ghcr.io/ggml-org/llama.cpp:full)

   "${aislado[@]}" --convert /origen --outfile /modelos/redsage-k-bf16.gguf --outtype bf16
   "${aislado[@]}" --quantize /modelos/redsage-k-bf16.gguf /modelos/redsage-k-Q4_K_M.gguf Q4_K_M
   ```

3. Calcular el SHA-256 del resultado, registrarlo en el inventario junto con el commit de origen y aplicar los controles LLM-05 a LLM-07.

La conversión necesita espacio para el original, el archivo intermedio y el resultado: unos 40 GB para un modelo de 8B y unos 125 GB para RISTA. Este procedimiento sigue la documentación de llama.cpp y está pendiente de prueba.
