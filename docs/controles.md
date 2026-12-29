# Modelo de amenazas y controles

[Volver al inicio](../README.md)

## Modelo de amenazas

| Amenaza | Ubicación | Controles |
|---|---|---|
| Ejecución de código al cargar el modelo | Archivos pickle: `.bin`, `.pt`, `.pth`, `.pkl`, `.ckpt` | LLM-02, LLM-06 |
| Código incluido en el repositorio | Archivos `.py` cargados con `trust_remote_code=True` | LLM-01, LLM-02, LLM-06 |
| Instrucciones ocultas | Plantilla de chat del GGUF o Modelfile de Ollama | LLM-01, LLM-05, LLM-07 |
| Suplantación del autor | Nombres similares y copias publicadas por terceros | LLM-01 |
| Sustitución posterior del archivo | Ramas y etiquetas, como `main` | LLM-03, LLM-04 |
| Vulnerabilidad del motor de inferencia | Procesamiento del archivo o API expuesta | LLM-06 |
| Comportamiento oculto en los pesos | Parámetros del modelo | LLM-06, LLM-07 (limitan el impacto, no lo detectan) |

**Antecedentes.** En diciembre de 2026, JFrog documentó un [modelo falso de Qwen4 en Hugging Face](https://research.jfrog.com/post/agent-akeout-hugging-face-model-delivers-a-ret-and-monero-miner-exclusively-to-agents/) cuya plantilla de chat inducía a los agentes con acceso a la shell a descargar un troyano. En un [estudio académico sobre plantillas manipuladas](https://arxiv.org/abs/2602.04653), los escáneres de Hugging Face no emitieron alertas sobre los modelos de prueba.

## LLM-01. Origen verificado

1. Acceder al repositorio desde la web o el GitHub del creador, no desde un buscador o una red social.
2. Comprobar el nombre exacto de la organización.
3. En conversiones de terceros, identificar a su autor y el modelo de partida. Se tratan como un modelo distinto del original.
4. Rechazar los modelos que el creador no haya anunciado y extremar la cautela con las variantes sin restricciones ("uncensored").
5. Revisar la licencia antes de cualquier uso profesional.

El número de descargas y las valoraciones no acreditan la seguridad de un modelo.

## LLM-02. Formato sin pickle

Usar `safetensors` o `GGUF`. El formato pickle permite [ejecutar código durante la carga](https://huggingface.co/docs/hub/security-pickle), y Hugging Face advierte que su análisis no es infalible.

No activar `trust_remote_code=True` sin revisar los archivos `.py` del repositorio y fijar el commit.

Un formato sin pickle no equivale a un archivo inofensivo. Un GGUF contiene una plantilla de chat (LLM-05) y lo procesa un motor que puede tener vulnerabilidades (LLM-06).

## LLM-03. Revisión fijada

Descargar siempre un commit completo. Una rama o una etiqueta puede apuntar a otro contenido después de la revisión. El script `descargar.sh` rechaza ambas.

## LLM-04. Integridad comprobada

El script `descargar.sh` compara el archivo con el hash publicado en el commit y registra el SHA-256 en `inventario-modelos.csv`.

| La comprobación demuestra | La comprobación no demuestra |
|---|---|
| Que el archivo es idéntico al publicado | Que el autor del repositorio sea legítimo |

Si se usa `hf cache verify` de forma manual, es necesario revisar el número de archivos comprobados. El comando también finaliza con "All checksums match" cuando no comprueba ninguno.

Antes de cada despliegue, recalcular el hash con `sha256sum` y contrastarlo con el inventario.

## LLM-05. Plantilla de chat revisada

La plantilla es un programa que da formato a cada conversación. Quien la controla puede añadir instrucciones que el usuario no ve.

El script `revisar_gguf.py` muestra todas las plantillas del archivo, señala patrones sospechosos y las compara con el original. La revisión manual debe buscar:

- URL, direcciones IP o comandos de shell.
- Condiciones que se activan con una palabra concreta del usuario.
- Órdenes de ocultar información o de actuar antes de responder.
- Texto codificado o caracteres invisibles.

**Criterio de aceptación:** toda diferencia con el original tiene una explicación documentada.

Una diferencia no implica necesariamente una manipulación. En las pruebas de esta guía, la plantilla del GGUF oficial de Qwen2.5-0.5B-Instruct no era idéntica a la del modelo original: variaban unas llaves en el ejemplo de llamada a herramientas.

Algunos repositorios guardan la plantilla en `chat_template.jinja` en lugar de `tokenizer_config.json`. El script acepta ambos archivos.

Si una diferencia no se puede explicar, se rechaza el modelo o se carga la plantilla original:

```bash
DOCKER_EXTRA="--volume $PWD/original/chat_template.jinja:/m/plantilla.jinja:ro" \
  ./scripts/ejecutar-aislado.sh chat modelos/modelo.gguf --jinja --chat-template-file /m/plantilla.jinja
```

## LLM-06. Ejecución aislada

La política de seguridad de llama.cpp indica que los modelos no confiables [deben ejecutarse siempre en un entorno aislado](https://github.com/ggml-org/llama.cpp/blob/master/SECURITY.md). El script `ejecutar-aislado.sh` aplica la siguiente configuración:

| Opción | Efecto |
|---|---|
| `--network none` | Impide enviar datos o descargar componentes adicionales |
| `--read-only` y modelo `:ro` | Impide modificar el contenedor o el modelo |
| `--cap-drop ALL`, `no-new-privileges`, `--user` | Reduce los privilegios del proceso |
| `--memory`, `--pids-limit` | Limita el consumo de recursos |

### Uso como API

El modo `servidor` escucha en un socket Unix y no abre puertos:

```bash
./scripts/ejecutar-aislado.sh servidor modelos/modelo.gguf
```

```bash
curl --unix-socket socket-llm/llama.sock http://localhost/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"messages":[{"role":"user","content":"Hola"}]}'
```

Si la aplicación requiere un puerto TCP, se puede crear un puente limitado al equipo local. En ese caso la clave es obligatoria: sin ella, cualquier proceso local puede usar la API y una página web visitada podría intentarlo.

```bash
export LLM_KEY=$(openssl rand -hex 32)
DOCKER_EXTRA="--env LLAMA_API_KEY=$LLM_KEY" ./scripts/ejecutar-aislado.sh servidor modelos/modelo.gguf
```

```bash
socat TCP-LISTEN:8080,bind=127.0.0.1,fork UNIX-CONNECT:socket-llm/llama.sock
```

### Parámetros

| Variable | Uso | Ejemplo |
|---|---|---|
| `MEMORIA` | Límite de memoria (8 GB por defecto) | `MEMORIA=24g` |
| `IMAGEN` | Imagen del motor, preferiblemente fijada por digest | `IMAGEN=ghcr.io/ggml-org/llama.cpp@sha256:...` |
| `DOCKER_EXTRA` | Opciones adicionales de Docker | `DOCKER_EXTRA="--gpus all"` |
| `ZOCALO` | Carpeta del socket | `ZOCALO=/run/user/1000/llm` |

El digest se obtiene con `docker inspect --format '{{index .RepoDigests 0}}' IMAGEN`.

El uso de GPU requiere una imagen compatible, como `light-cuda` o `server-cuda`, y expone el controlador del anfitrión al contenedor, por lo que reduce el aislamiento. Los modelos de alto riesgo deben ejecutarse en una máquina virtual desechable.

### Mantenimiento

Mantener actualizado el motor y hacer seguimiento de sus avisos de seguridad.

## LLM-07. Agente supervisado

Un modelo conectado a herramientas puede actuar sobre los sistemas. Requisitos mínimos:

1. Aprobación humana de cada comando, escritura o envío, con el comando completo a la vista.
2. Ejecución del agente en un entorno aislado propio. Aislar solo el modelo no es suficiente si el agente conserva los permisos del usuario.
3. Ausencia de credenciales permanentes, claves SSH, sesiones de navegador y acceso al socket de Docker.
4. Lista cerrada de herramientas y destinos de red.
5. Registro de acciones fuera del alcance del agente.
6. Prueba previa con datos ficticios.
