# Revisión de soberanía de Edder

## Afirmación

Edder tiene **inferencia local** y es **offline-capable** tras la descarga inicial de modelos. La arquitectura es **totalmente local en el procesamiento**. No es "100 % privado".

## Qué sale de la máquina

| Flujo | Destino | Cuándo ocurre | Controlado por |
|---|---|---|---|
| Clonado del repositorio | GitHub | Instalación | Usuario |
| Dependencias de Python | Índice de paquetes | Instalación | Usuario |
| Descarga de modelos | Hugging Face | Antes del uso | Usuario |
| Consultas DNS | Proveedor de red | Durante el uso | Sistema operativo |
| Audio y transcripciones | Ninguno | Nunca, en el flujo principal | Edder |

## Evidencia de la prueba

| Prueba | Resultado | Fecha |
|---|---|---|
| Puertos escuchando (`netstat -ano`) | [Solo 127.0.0.1 / hallazgo] | [Fecha] |
| Tarea completa con Wi-Fi desactivado | [Completada / no completada] | [Fecha] |
| Conteo de componentes locales | [10 de 13, por ejemplo] | [Fecha] |
| Hash del paquete | [SHA-256 verificado] | [Fecha] |

## Políticas

**Bloqueado (no modificable sin revisión):**
- Enlace del servidor a 127.0.0.1
- Registro de auditoría activo
- Lista de dominios permitidos fuera de la configuración de usuario

**Ajustable (configuración del usuario):**
- Rutas de modelos y salida
- Tamaño de segmento
- Nivel de log

## Mitigación aplicada

- **Riesgo:** [VERIFICAR, por ejemplo: salida de red no controlada]
- **Antes:** [Resultado]
- **Después:** [Resultado]

## Riesgos abiertos

- Dependencias de terceros sin revisión de seguridad completa.
- Audios reales de larga duración no probados.
- Sin política de retención para transcripciones.

## Decisión de liberación

**Decisión:** [Liberar para uso de prueba / No liberar / Liberar con condiciones]

**Base de la decisión:** la decisión se apoya en las pruebas medidas (puertos, red restringida, log, hash). Los riesgos abiertos impiden liberar para producción.

**Condiciones:** [VERIFICAR]

**Revisor:** [Nombre]
**Fecha:** [Fecha]
