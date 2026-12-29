# Correspondencia con marcos de referencia

[Volver al inicio](../README.md)

Esta correspondencia es una interpretación propia y orientativa. Aplicar la guía no equivale a cumplir ninguno de estos marcos ni a obtener una certificación.

| Control | NIST AI RMF 1.0 | ISO/IEC 42001:2023, anexo A | CIS Controls v8.1 |
|---|---|---|---|
| LLM-01 Origen | GOVERN 6.1, MAP 4.1 | A.10.3 Proveedores | 16.5 Componentes de terceros actualizados y confiables |
| LLM-02 Formato | MAP 4.2 | A.4.4 Herramientas | 16.5 Componentes de terceros actualizados y confiables |
| LLM-03 Revisión<br>LLM-04 Integridad | GOVERN 1.6 | A.4.2 Documentación de recursos | 2.1 Inventario de software; 16.4 Inventario de componentes de terceros |
| LLM-05 Plantilla | MAP 4.2, MEASURE 2.7 | A.6.2.4 Verificación y validación | 16.5 Componentes de terceros actualizados y confiables |
| LLM-06 Aislamiento | MANAGE 3.1 | A.4.5 Recursos de cómputo; A.6.2.5 Despliegue | 4.1 Configuración segura; 13.4 Filtrado entre segmentos |
| LLM-06 Mantenimiento | MANAGE 3.1 | A.6.2.6 Operación y monitoreo | 7.1 Gestión de vulnerabilidades; 7.4 Parches de aplicaciones |
| LLM-07 Agente | MANAGE 2.4 | A.6.2.8 Registro de eventos; A.9.2 Uso responsable | 8.2 Recolección de registros |
| Respuesta a incidentes | GOVERN 6.2, MANAGE 2.4 | A.8.4 Comunicación de incidentes | 17 Gestión de la respuesta a incidentes |

Los títulos de ISO/IEC 42001 y CIS Controls proceden de resúmenes públicos y están traducidos. Deben contrastarse con los documentos oficiales antes de citarlos en una auditoría.

## Otras publicaciones de NIST

Estado comprobado el 29 de diciembre de 2026.

### Publicaciones finales

| Control | SP 800-218A, desarrollo seguro para IA generativa | AI 600-1, perfil de IA generativa |
|---|---|---|
| LLM-01 Origen | PW.4.4: verificar la procedencia de los modelos adquiridos | GV-6.1: diligencia sobre terceros; MG-3.1-005: revisar las fichas de modelos de terceros |
| LLM-02 Formato | PW.4.4: analizar los modelos en busca de vulnerabilidades y contenido malicioso antes de usarlos | MG-3.1-002: probar riesgos de la cadena de suministro, como el malware |
| LLM-03 Revisión<br>LLM-04 Integridad | PW.4.4: verificar la integridad; PS.3.2: registrar la procedencia del modelo y sus componentes | GV-1.6-003: datos que debe contener el inventario |
| LLM-05 Plantilla | PW.4.4: probar a fondo los componentes adquiridos | MS-2.7: evaluación de seguridad, incluida la inyección de instrucciones |
| LLM-06 Aislamiento | PO.5.1: separar entornos y aplicar el mínimo privilegio | MG-3.1-001: aplicar controles a los modelos de terceros |
| LLM-07 Agente | Sin correspondencia directa | MS-2.7: evaluación de seguridad, incluida la inyección de instrucciones |
| Respuesta a incidentes | Sin correspondencia directa | GV-6.2: incidentes de terceros; MG-2.4: criterios de desactivación |

SP 800-218A se dirige también a las organizaciones que adquieren sistemas de IA, no solo a quienes los desarrollan.

**AI 100-2 E2025, aprendizaje automático adversario.** Es una taxonomía de ataques y mitigaciones, no un catálogo de controles. Sirve de base para el modelo de amenazas: incluye el envenenamiento de modelos en la cadena de suministro (sección 2.3.4), los ataques a la cadena de suministro de la IA generativa (3.2), la inyección indirecta de instrucciones (3.4) y la seguridad de los agentes (3.5). Considera un problema abierto diseñar modelos robustos frente al envenenamiento en la cadena de suministro, lo que coincide con la limitación principal de esta guía.

### Borradores en seguimiento

No deben citarse como requisitos vigentes.

| Publicación | Estado | Relevancia |
|---|---|---|
| [SP 2400-101, SI RMF 2.0](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.2400-101.ipd.pdf) | Borrador público del 9 de diciembre de 2026. Comentarios hasta el 8 de febrero de 2027 | Actualiza el AI RMF 1.0 |
| [IR 8605](https://csrc.nist.gov/pubs/ir/8605/ipd) y [IR 8605A](https://csrc.nist.gov/pubs/ir/8605/a/ipd), perfiles de controles de SP 800-53 | Borradores públicos del 11 de diciembre de 2026. Comentarios hasta el 12 de febrero de 2027 | IR 8605A cubre sistemas predictivos. NIST prevé publicar en 2027 los volúmenes de sistemas generativos y de agentes, los más cercanos a esta guía |
| [IR 8596, Cyber AI Profile](https://csrc.nist.gov/pubs/ir/8596/iprd) | Borrador preliminar del 16 de diciembre de 2025 | Aplica el Cybersecurity Framework 2.0 a la IA |

Los borradores de diciembre de 2026 usan "Super Intelligence" (SI) en lugar de "Artificial Intelligence" (AI). El cambio de nombre procede de una orden ejecutiva del 29 de septiembre de 2026 y no modifica los documentos anteriores.

La tabla principal cita el AI RMF 1.0, que es la última versión final. El borrador 2.0 declara que mantiene la compatibilidad con las correspondencias existentes, pero modifica la redacción de varias subcategorías. La tabla se revisará cuando se publique la versión final.

### Documentos

- [AI RMF](https://www.nist.gov/itl/ai-risk-management-framework)
- [AI 600-1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf)
- [SP 800-218A](https://csrc.nist.gov/pubs/sp/800/218/a/final)
- [AI 100-2 E2025](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-2e2025.pdf)
- [Perfiles de controles de SP 800-53 para sistemas de IA](https://csrc.nist.gov/projects/cosis)
