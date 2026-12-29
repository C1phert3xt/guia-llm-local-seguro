# Soberanía de datos

[Volver al inicio](../README.md)

## Qué aporta un modelo local

Al consultar un servicio de IA en la nube, el contenido de la consulta se envía a la infraestructura del proveedor. En un equipo de seguridad, ese contenido suele incluir:

- Direcciones IP, nombres de equipos y topología de red.
- Registros de firewall, EDR, SIEM y autenticación.
- Informes de vulnerabilidades y hallazgos de pentesting.
- Datos personales, credenciales y código fuente incluidos en las evidencias.

Con un modelo local, la inferencia se realiza en el propio equipo y **no es necesario enviar esos datos a un proveedor de IA**. La organización conserva el control sobre su ubicación, acceso y conservación.

| Concepto | Significado en esta guía |
|---|---|
| Residencia | Lugar donde se almacenan y procesan los datos |
| Soberanía | Capacidad de decidir quién accede a los datos, bajo qué normas y jurisdicción |

## Qué no garantiza

Ejecutar el modelo en local no impide por sí solo que los datos salgan. Estas son las vías habituales:

| Vía de salida | Ejemplo | Medida |
|---|---|---|
| Modelos o funciones en la nube | Una aplicación local que ofrece también modelos remotos o búsqueda web | Desactivarlos. En Ollama, `OLLAMA_NO_CLOUD=1` |
| Herramientas del agente | Navegación, correo, servidores MCP o comandos como `curl` | Lista cerrada de herramientas y destinos (LLM-07) |
| Telemetría y funciones para compartir | Informes de uso o botones para publicar conversaciones | Revisar la configuración y bloquear la salida de red |
| Puertos expuestos | API accesible desde otras redes sin autenticación | Socket Unix o `127.0.0.1` con clave (LLM-06) |
| Copias y sincronización | Historiales o registros guardados en una carpeta sincronizada con la nube | Excluirlos de la sincronización y cifrar las copias |
| Modelo manipulado | Instrucciones ocultas que inducen al agente a enviar datos | Controles LLM-01 a LLM-05 y ejecución sin red |

La descarga del modelo y las actualizaciones sí usan Internet, pero no requieren enviar datos de la organización.

## Cómo comprobarlo

`ejecutar-aislado.sh` ejecuta el modelo con `--network none`. Con el modo `servidor` en marcha, obtener el identificador del contenedor en otra terminal:

```bash
docker ps
```

Comprobar que no tiene red y que ninguna interfaz ha transmitido datos:

```bash
docker inspect --format '{{.HostConfig.NetworkMode}}' ID
docker exec ID cat /proc/net/dev
```

**Resultado esperado:** el primer comando devuelve `none`. El segundo muestra solo la interfaz interna `lo`.

En las pruebas de esta guía, el contenedor respondió a una consulta con `lo` como única interfaz y cero bytes transmitidos.

Esta comprobación cubre el contenedor del modelo. La aplicación o el agente que lo consulta se ejecuta aparte y debe verificarse por separado, por ejemplo con reglas de salida en el firewall y revisión de sus conexiones.

## Tratamiento de los datos en local

Los datos que no salen también necesitan protección:

1. Clasificar la información antes de usarla con el modelo.
2. Reducirla al mínimo necesario. Eliminar credenciales y seudonimizar datos personales cuando sea posible.
3. Cifrar el disco donde se guardan consultas, respuestas y registros.
4. Limitar el acceso y definir un plazo de conservación.
5. Documentar el flujo de datos, incluidas las herramientas del agente.

## Correspondencia con marcos de referencia

**Ninguna de estas normas exige ejecutar los modelos en local.** Un modelo local facilita cumplir algunos de sus objetivos, pero no equivale a cumplirlos.

| Objetivo | ISO/IEC | CIS Controls v8.1 | NIST |
|---|---|---|---|
| Conocer los datos y sus flujos | 27001 A.5.12 Clasificación de la información; 42001 A.4.3 Recursos de datos | 3.2 Inventario de datos; 3.7 Clasificación; 3.8 Documentar los flujos de datos | CSF 2.0 ID.AM-03 e ID.AM-07 |
| Controlar la salida de información | 27001 A.5.14 Transferencia de información; A.8.12 Prevención de fuga de datos | 3.13 Prevención de pérdida de datos; 13.4 Filtrado entre segmentos | SP 800-53 AC-4 y SC-7, en especial SC-7(5), denegar por defecto |
| Gestionar proveedores y nube | 27001 A.5.19 Relaciones con proveedores; A.5.23 Servicios en la nube; 42001 A.10.3 Proveedores | 15.1 Inventario de proveedores; 15.5 Evaluación de proveedores | CSF 2.0 GV.SC-07; SP 800-53 SA-9(5), ubicación del procesamiento y almacenamiento; AI 600-1 GV-6.1-009 |
| Proteger datos personales | 27001 A.5.34 Privacidad y protección de datos personales | 3.1 Proceso de gestión de datos | AI 600-1, sección 2.4 Privacidad de datos, y MP-4.1-001 |
| Proteger los datos almacenados y en uso | 27001 A.8.12 Prevención de fuga de datos | 3.3 Control de acceso; 3.4 Conservación; 3.11 Cifrado en reposo | CSF 2.0 PR.DS-01 y PR.DS-10 |

Las referencias 27001 corresponden al anexo A de la edición 2022, y las 42001, al anexo A de la edición 2023. Los títulos están traducidos y deben contrastarse con los documentos oficiales antes de citarlos en una auditoría.

La ley aplicable depende del país, del tipo de datos y de los contratos vigentes. Esta guía no constituye asesoramiento legal.

## Fuentes

- NIST. [Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework)
- NIST. [SP 800-53 Rev. 5](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf)
- NIST. [AI 600-1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf)
- CIS. [CIS Critical Security Controls](https://www.cisecurity.org/controls/cis-controls-navigator)
- Ollama. [FAQ](https://docs.ollama.com/faq)
