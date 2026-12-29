# Respuesta ante un modelo sospechoso

[Volver al inicio](../README.md)

## Criterios de activación

- La plantilla de chat contiene instrucciones, URL o comandos sin explicación.
- El agente solicita o ejecuta acciones ajenas a la tarea.
- El modelo o su repositorio aparece en un aviso de seguridad o ha sido retirado.
- El SHA-256 no coincide con el inventario.

## Procedimiento

| Fase | Acciones |
|---|---|
| 1. Contención | Detener el modelo y el agente. Desconectar el equipo de la red. No apagarlo si se requiere análisis forense de la memoria. |
| 2. Preservación | Conservar el archivo, su SHA-256, el repositorio, el commit y los registros del agente y del motor. |
| 3. Alcance | Determinar las herramientas disponibles, los comandos ejecutados y las credenciales y archivos accesibles. |
| 4. Credenciales | Rotar desde un equipo limpio todas las credenciales que estuvieran al alcance. |
| 5. Erradicación | Buscar persistencia en tareas programadas, servicios, claves SSH y programas de inicio. Reinstalar el equipo si se ejecutó código desconocido en el anfitrión. |
| 6. Comunicación | Avisar a la plataforma de origen y a los usuarios del mismo archivo, identificados mediante el inventario. |
| 7. Mejora | Documentar la causa y actualizar los controles. |
