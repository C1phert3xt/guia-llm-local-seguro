# Requisitos e instalación

[Volver al inicio](../README.md)

Este documento parte de un equipo sin preparar. Si `nvidia-smi` y `docker run hello-world` ya funcionan, se puede pasar al [inicio rápido](../README.md#inicio-rápido).

## 1. Hardware

**No es obligatorio disponer de una GPU.** llama.cpp funciona solo con CPU, con respuestas más lentas. Una GPU NVIDIA RTX es recomendable a partir de modelos de 8B y para un uso frecuente.

El factor decisivo es la memoria: el modelo debe caber en la VRAM de la GPU o, si se usa la CPU, en la RAM. Si no cabe en la VRAM, llama.cpp puede repartirlo entre ambas, con menor velocidad.

| Tamaño del modelo | Archivo Q4_K_M | VRAM orientativa | RAM orientativa sin GPU |
|---|---|---|---|
| 4B | 2,5 GB | 6 GB | 8 GB |
| 8B | 5,0 GB | 8 GB | 16 GB |
| 14B | 9,0 GB | 12 GB | 24 GB |
| 32B | 19,8 GB | 24 GB | 32 GB |

Los tamaños de archivo corresponden a los GGUF oficiales de Qwen3. Las cifras de memoria son estimaciones propias con margen para un contexto moderado. Un contexto largo requiere más.

**Requisitos comunes**

- Procesador de 64 bits.
- Espacio en disco para el modelo y la imagen de Docker. Se recomienda reservar al menos 30 GB.
- Para usar GPU, una tarjeta NVIDIA compatible con CUDA. La serie RTX lo es. Ollama requiere además la [versión 550 o posterior del driver](https://github.com/ollama/ollama/blob/main/docs/gpu.mdx), o la 570 en tarjetas GTX 10xx y anteriores.

La selección de modelos por VRAM está en [modelos.md](modelos.md).

Las GPU AMD quedan fuera del alcance de esta guía, aunque llama.cpp publica imágenes para ROCm y Vulkan.

## 2. Entorno de instalación

| Entorno | Uso de la GPU | Observaciones |
|---|---|---|
| Ubuntu instalado en el equipo | Sí | Opción recomendada por su sencillez |
| Kali instalado en el equipo | Sí | Requiere cabeceras del kernel y repositorios `contrib` y `non-free` |
| WSL2 en Windows | Sí | El driver se instala en Windows, nunca dentro de WSL |
| Máquina virtual en VMware Workstation | No | [No ofrece paso directo de la GPU](https://community.broadcom.com/vmware-cloud-foundation/question/gpu-passthrough-for-vmware-workstation-pro). Usar solo CPU |

En una máquina virtual de VMware Workstation se deben omitir los pasos 3 y 5 y elegir un modelo pequeño.

## 3. Driver de NVIDIA

En Ubuntu o Kali instalados en el equipo, comprobar primero qué tarjeta detecta el sistema y si Secure Boot está activado. En WSL2, pasar directamente a su [apartado](#wsl2).

```bash
lspci | grep -Ei 'vga|3d|display'
mokutil --sb-state
```

### Ubuntu

Procedimiento de la [documentación de Ubuntu](https://ubuntu.com/server/docs/how-to/graphics/install-nvidia-drivers/):

```bash
sudo apt update && sudo apt upgrade -y
sudo reboot
```

```bash
sudo ubuntu-drivers list
sudo ubuntu-drivers install
sudo reboot
```

En un servidor sin entorno gráfico, usar `sudo ubuntu-drivers install --gpgpu` e instalar después el paquete `nvidia-utils` de la misma versión.

`ubuntu-drivers` instala por defecto drivers firmados, compatibles con Secure Boot. No se recomienda mezclarlo con el instalador `.run` de NVIDIA.

### Kali

Procedimiento de la [documentación de Kali](https://www.kali.org/docs/general-use/install-nvidia-drivers-on-kali-linux). Está pensado para una instalación en el equipo, no en una máquina virtual.

1. Confirmar que los repositorios incluyen `contrib` y `non-free`:

   ```bash
   grep "contrib non-free" /etc/apt/sources.list.d/kali.sources
   ```

   Si no aparece ninguna línea, editar ese archivo para que `Components` contenga `main contrib non-free non-free-firmware`. En instalaciones antiguas, la configuración puede estar en `/etc/apt/sources.list`.

2. Actualizar el sistema y reiniciar, para que el kernel en uso coincida con las cabeceras:

   ```bash
   sudo apt update
   sudo apt -y full-upgrade
   sudo reboot
   ```

3. Instalar las cabeceras y el driver:

   ```bash
   sudo apt install -y linux-headers-amd64
   sudo apt install -y nvidia-driver nvidia-cuda-toolkit
   sudo reboot
   ```

   `nvidia-cuda-toolkit` no es necesario para esta guía, porque la imagen de llama.cpp incluye sus bibliotecas. Es útil para otras herramientas, como las que compilan código CUDA.

La documentación de Kali no trata Secure Boot. Si está activado, el kernel puede rechazar un módulo sin firmar. En ese caso, firmar el módulo o desactivar Secure Boot tras valorar el riesgo.

### WSL2

Estos pasos son iguales para Ubuntu y Kali.

1. Identificar la tarjeta desde PowerShell. `lspci` no muestra el modelo real dentro de WSL2:

   ```powershell
   Get-CimInstance Win32_VideoController | Select-Object Name, DriverVersion
   ```

2. Instalar el [driver de NVIDIA para Windows](https://www.nvidia.com/Download/index.aspx).

3. Actualizar WSL, reiniciarlo y confirmar que la distribución usa la versión 2:

   ```powershell
   wsl --update
   wsl --shutdown
   wsl --list --verbose
   ```

NVIDIA indica [no instalar ningún driver de Linux dentro de WSL](https://docs.nvidia.com/cuda/wsl-user-guide/index.html). En Kali sobre WSL2 no se deben instalar `nvidia-driver` ni las cabeceras del kernel.

Si `nvidia-smi` no se encuentra dentro de WSL2, usar `/usr/lib/wsl/lib/nvidia-smi`.

Docker necesita [systemd](https://learn.microsoft.com/en-us/windows/wsl/systemd) para arrancar como servicio. Si `systemctl` indica que el sistema no se inició con systemd, añadir estas líneas a `/etc/wsl.conf` dentro de la distribución y ejecutar `wsl --shutdown` en PowerShell:

```ini
[boot]
systemd=true
```

### Comprobación

```bash
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
```

Debe mostrar el modelo de la tarjeta, su memoria y la versión del driver. Con la memoria se puede elegir un modelo en [modelos.md](modelos.md).

## 4. Docker y herramientas

En Ubuntu y Kali:

```bash
sudo apt update
sudo apt install -y docker.io python3-venv curl jq
sudo systemctl enable --now docker
sudo docker run --rm hello-world
```

`socat` solo es necesario para el puente TCP descrito en el control LLM-06.

Los scripts ejecutan `docker` sin `sudo`. Para permitirlo:

```bash
sudo usermod -aG docker "$USER"
```

Cerrar la sesión y volver a entrar para aplicar el cambio.

**Implicación de seguridad:** el grupo `docker` [concede privilegios equivalentes a root](https://docs.docker.com/engine/install/linux-postinstall/). Se debe añadir solo a usuarios que ya administren el equipo, y nunca a la cuenta con la que se ejecuta un agente. El [modo rootless](https://docs.docker.com/engine/security/rootless/) es una alternativa más restrictiva.

## 5. GPU dentro del contenedor

El driver no basta para usar la GPU desde Docker. También se necesita [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html):

```bash
sudo apt-get install -y --no-install-recommends ca-certificates curl gnupg2

curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey \
  | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg

curl -fsSL https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list \
  | sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' \
  | sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

NVIDIA indica que estas instrucciones deberían funcionar en distribuciones derivadas de Debian, pero no menciona Kali de forma expresa.

Comprobar el acceso desde un contenedor:

```bash
docker run --rm --gpus all ubuntu nvidia-smi
```

Ejecutar un modelo con GPU:

```bash
IMAGEN=ghcr.io/ggml-org/llama.cpp:light-cuda DOCKER_EXTRA="--gpus all" \
  ./scripts/ejecutar-aislado.sh chat modelos/modelo.gguf
```

El uso de GPU reduce el aislamiento, como se explica en el control [LLM-06](controles.md#llm-06-ejecución-aislada).

## 6. Problemas frecuentes

| Síntoma | Causa probable | Acción |
|---|---|---|
| `nvidia-smi` no se encuentra | Driver no instalado, o falta `nvidia-utils` en un servidor | Repetir el paso 3 |
| `nvidia-smi` no se comunica con el driver | Módulo no cargado: faltan cabeceras, Secure Boot lo rechaza o no se reinició | Revisar `mokutil --sb-state`, las cabeceras y reiniciar |
| `Driver/library version mismatch` | El driver se actualizó sin reiniciar | Reiniciar |
| Docker no reconoce `--gpus all` | Falta NVIDIA Container Toolkit o reiniciar Docker | Repetir el paso 5 |
| El proceso termina por falta de memoria | El modelo no cabe | Elegir un modelo menor, reducir el contexto con `-c 4096` o ampliar `MEMORIA` |
| `permission denied` en el socket de Docker | El usuario no pertenece al grupo `docker` | Repetir el paso 4 y volver a iniciar sesión |
