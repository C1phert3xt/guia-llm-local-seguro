# Configuración segura de Ollama

[Volver al inicio](../README.md)

## Versión mínima

Usar la versión 0.35.0 o posterior. CERT Polska publicó [CVE-2026-103663](https://cert.pl/en/posts/2026/10/CVE-2026-103663/): un atacante no autenticado con acceso a la API puede escribir archivos fuera del almacén de modelos. En la mayoría de las imágenes de Docker, esto permite ejecutar código como root tras un reinicio.

```bash
ollama --version
```

## Configuración

| Requisito | Configuración |
|---|---|
| API accesible solo desde el equipo | Conservar el valor por defecto, [`127.0.0.1:11434`](https://docs.ollama.com/faq) |
| Puerto restringido en Docker | `-p 127.0.0.1:11434:11434` |
| Funciones en la nube desactivadas | `OLLAMA_NO_CLOUD=1` y reiniciar el servicio |
| Acceso remoto, si es imprescindible | Proxy inverso con autenticación y TLS |

## Importación de un modelo revisado

Aplicar primero los controles LLM-01 a LLM-05 e importar después el archivo local, en lugar de descargarlo directamente con Ollama.

1. Crear un archivo `Modelfile`:

   ```dockerfile
   FROM ./modelos/modelo.gguf
   ```

2. Crear el modelo:

   ```bash
   ollama create mi-modelo
   ```

3. Revisar la configuración resultante, en especial `SYSTEM`, `TEMPLATE` y `MESSAGE`:

   ```bash
   ollama show --modelfile mi-modelo
   ```
