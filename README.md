# Guía para descargar y ejecutar un LLM local de forma segura

![Los siete controles en tres fases. Selección y descarga: LLM-01 origen verificado, LLM-02 formato sin pickle, LLM-03 revisión fijada. Verificación: LLM-04 integridad comprobada, LLM-05 plantilla revisada. Operación: LLM-06 ejecución aislada, LLM-07 agente supervisado.](docs/img/controles.png)

Procedimiento técnico para seleccionar, descargar, verificar y ejecutar un LLM (*Large Language Model*, modelo de lenguaje de gran tamaño) de pesos abiertos en infraestructura propia.

| | |
|---|---|
| **Versión** | 1.0 |
| **Fecha de revisión** | 29 de diciembre de 2026 |
| **Responsable** | Clipeus Lab |
| **Próxima revisión** | Trimestral, o ante una vulnerabilidad relevante del motor de inferencia |

## Resumen

Ejecutar un modelo en infraestructura propia evita enviar datos a un proveedor externo. No protege frente a un modelo manipulado. Un archivo descargado puede ejecutar código al cargarse, incluir instrucciones ocultas en su plantilla de chat o aprovechar un fallo del motor que lo procesa.

Esta guía define siete controles. Los cinco primeros reducen la probabilidad de introducir un modelo malicioso. Los dos últimos limitan el impacto si los anteriores fallan.

## Soberanía de datos

Con un modelo local, las direcciones IP, los registros y la información sensible de la organización no tienen que enviarse a un proveedor de IA para analizarlos.

Esto solo se cumple si tampoco salen por otras vías: modelos en la nube de la propia aplicación, herramientas del agente, telemetría o puertos expuestos. Por ese motivo, esta guía ejecuta el modelo en un contenedor sin red.

Las vías de salida, la forma de comprobarlo y la correspondencia con ISO/IEC 27001, ISO/IEC 42001, CIS Controls y NIST están en [docs/soberania-de-datos.md](docs/soberania-de-datos.md).

## Alcance

**Incluye** modelos en formato GGUF y safetensors obtenidos de Hugging Face, y su ejecución con llama.cpp u Ollama en Linux o WSL2.

**No incluye** el entrenamiento, el ajuste fino, los servicios de IA en la nube ni la evaluación de sesgos o de calidad de las respuestas.

## Controles

<table>
<thead>
<tr><th>ID</th><th>Control</th><th>Objetivo</th><th>Evidencia</th></tr>
</thead>
<tbody>
<tr><td nowrap>LLM-01</td><td>Origen verificado</td><td>Evitar la suplantación del autor</td><td>Repositorio y licencia</td></tr>
<tr><td nowrap>LLM-02</td><td>Formato sin pickle</td><td>Evitar la ejecución de código al cargar</td><td>Extensión del archivo</td></tr>
<tr><td nowrap>LLM-03</td><td>Revisión fijada</td><td>Evitar cambios posteriores a la revisión</td><td>Commit completo</td></tr>
<tr><td nowrap>LLM-04</td><td>Integridad comprobada</td><td>Confirmar que el archivo es el publicado</td><td>SHA-256 en el inventario</td></tr>
<tr><td nowrap>LLM-05</td><td>Plantilla revisada</td><td>Detectar instrucciones ocultas</td><td>Informe de <code>revisar_gguf.py</code></td></tr>
<tr><td nowrap>LLM-06</td><td>Ejecución aislada</td><td>Evitar fugas y limitar el impacto</td><td>Configuración del contenedor</td></tr>
<tr><td nowrap>LLM-07</td><td>Agente supervisado</td><td>Impedir acciones no autorizadas</td><td>Registro de aprobaciones</td></tr>
</tbody>
</table>

El detalle de cada control está en [docs/controles.md](docs/controles.md).

## Inicio rápido

### Requisitos previos

| Requisito | Detalle |
|---|---|
| Sistema | Ubuntu o Kali, o WSL2 en Windows |
| Memoria | Suficiente para el modelo: unos 8 GB de RAM para uno de 4B sin GPU |
| GPU | Opcional. Se recomienda una NVIDIA RTX a partir de modelos de 8B |
| Driver de NVIDIA y NVIDIA Container Toolkit | Solo si se usa GPU |
| Programas | Python 3, Docker, `curl` y `jq` |

### Comprobar la tarjeta e instalar el driver

Solo es necesario si se va a usar GPU. Sin ella, continuar en [Preparación](#preparación).

**1. Identificar la tarjeta**

En Ubuntu o Kali:

```bash
lspci | grep -Ei 'vga|3d|display'
```

En Windows, desde PowerShell. En WSL2 no se debe usar `lspci`, porque no muestra el modelo real de la tarjeta:

```powershell
Get-CimInstance Win32_VideoController | Select-Object Name, DriverVersion
```

Si no aparece ninguna tarjeta NVIDIA, se debe usar solo la CPU.

**2. Instalar el driver, según el entorno**

Ubuntu. El primer comando marca el driver recomendado (`recommended`):

```bash
ubuntu-drivers devices
sudo ubuntu-drivers install
sudo reboot
```

Kali. Actualizar y reiniciar antes de instalar:

```bash
sudo apt update && sudo apt -y full-upgrade
sudo reboot
```

```bash
sudo apt install -y linux-headers-amd64 nvidia-driver
sudo reboot
```

WSL2, con Ubuntu o con Kali. Instalar el [driver de NVIDIA para Windows](https://www.nvidia.com/Download/index.aspx) y, después, ejecutar en PowerShell:

```powershell
wsl --update
wsl --shutdown
```

**No instalar ningún driver de NVIDIA dentro de WSL2**, tampoco `nvidia-driver` en Kali.

**3. Comprobar el driver y la memoria de la tarjeta**

Funciona en los tres entornos:

```bash
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
```

Con el valor de `memory.total` se puede elegir un modelo en [docs/modelos.md](docs/modelos.md).

Para usar la GPU desde Docker falta un paso más, NVIDIA Container Toolkit. Ese paso, la instalación de Docker y la solución de problemas están en [docs/requisitos.md](docs/requisitos.md).

### Preparación

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install huggingface_hub gguf
```

**1. Descargar una revisión concreta, verificar su integridad y registrarla**

```bash
./scripts/descargar.sh ORG/REPO COMMIT modelo.gguf modelos
```

El commit completo, de 40 caracteres, figura en **Files and versions > History** del repositorio en Hugging Face.

**2. Comparar la plantilla de chat con la del modelo original**

```bash
hf download ORG/REPO-ORIGINAL tokenizer_config.json --revision COMMIT-ORIGINAL --local-dir original
python scripts/revisar_gguf.py modelos/modelo.gguf --original original/tokenizer_config.json
```

**3. Ejecutar el modelo sin red, sin privilegios y en solo lectura**

```bash
./scripts/ejecutar-aislado.sh chat modelos/modelo.gguf
```

## Contenido del repositorio

| Ruta | Descripción |
|---|---|
| [docs/requisitos.md](docs/requisitos.md) | Hardware, drivers de NVIDIA en Ubuntu, Kali y WSL2, Docker y problemas frecuentes |
| [docs/modelos.md](docs/modelos.md) | Modelos para Blue Team y Red Team con 10, 12, 16, 24 y 32 GB de VRAM |
| [docs/controles.md](docs/controles.md) | Modelo de amenazas y detalle de los siete controles |
| [docs/soberania-de-datos.md](docs/soberania-de-datos.md) | Protección de la información sensible y vías de salida de datos |
| [docs/ollama.md](docs/ollama.md) | Configuración segura de Ollama |
| [docs/respuesta-a-incidentes.md](docs/respuesta-a-incidentes.md) | Actuación ante un modelo sospechoso |
| [docs/marcos-de-referencia.md](docs/marcos-de-referencia.md) | Correspondencia con NIST (AI RMF, AI 600-1, SP 800-218A y AI 100-2), ISO/IEC 42001 y CIS Controls |
| [plantillas/lista-de-comprobacion.md](plantillas/lista-de-comprobacion.md) | Registro de aprobación de un modelo |
| [plantillas/inventario-modelos.csv](plantillas/inventario-modelos.csv) | Inventario de modelos |
| [scripts/](scripts/) | Descarga, revisión y ejecución aislada |

## Limitaciones

- Ningún control de esta guía detecta un comportamiento oculto en los pesos. Un modelo puede superar los siete y estar manipulado.
- Las señales de `revisar_gguf.py` son heurísticas y se pueden evadir. No sustituyen la lectura de la plantilla.
- `revisar_gguf.py` también procesa el archivo. Ante un modelo de alto riesgo, debe ejecutarse en una máquina virtual.
- Un contenedor comparte el núcleo con el anfitrión y no ofrece el aislamiento de una máquina virtual.

## Estado de las pruebas

| Componente | Estado |
|---|---|
| `descargar.sh` y `revisar_gguf.py` | Probados con el GGUF oficial de Qwen2.5-0.5B-Instruct |
| `ejecutar-aislado.sh`, modos `chat` y `servidor` | Probados con el paquete de llama.cpp de conda-forge. Pendiente con la imagen oficial de Docker |
| Instalación de drivers, Docker y NVIDIA Container Toolkit | Basada en la documentación oficial. Pendiente de prueba en equipos físicos |
| Modelos recomendados y conversión a GGUF | Origen, licencia y tamaño comprobados. Pendiente de prueba en cada GPU |
| Uso de GPU, puente TCP con `socat` y configuración de Ollama | Pendientes de prueba |

## Fuentes

- JFrog Security Research. [Agent Takeout](https://research.jfrog.com/post/agent-akeout-hugging-face-model-delivers-a-ret-and-monero-miner-exclusively-to-agents/)
- [Inference-Time Backdoors via Chat Templates](https://arxiv.org/abs/2602.04653)
- Hugging Face. [Pickle Scanning](https://huggingface.co/docs/hub/security-pickle)
- Hugging Face. [Command Line Interface](https://huggingface.co/docs/huggingface_hub/guides/cli)
- llama.cpp. [Security Policy](https://github.com/ggml-org/llama.cpp/blob/master/SECURITY.md)
- Ollama. [FAQ](https://docs.ollama.com/faq)
- CERT Polska. [CVE-2026-103663](https://cert.pl/en/posts/2026/10/CVE-2026-103663/)
- NIST. [AI RMF Core](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/)
- NIST. [AI 600-1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf), [SP 800-218A](https://csrc.nist.gov/pubs/sp/800/218/a/final) y [AI 100-2 E2025](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-2e2025.pdf)

## Licencia

Distribuido bajo la [licencia MIT](LICENSE).
