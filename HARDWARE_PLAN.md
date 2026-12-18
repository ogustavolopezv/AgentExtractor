# Plan de hardware de Edder

## Perfil de la máquina de referencia

| Componente | Valor |
|---|---|
| CPU | Intel Core i5-11400F @ 2.6 GHz (6 núcleos, 12 hilos) |
| RAM | 16 GB |
| GPU | NVIDIA GeForce RTX 3070, 8 GB VRAM dedicada |
| NPU | No disponible |

Nota: Windows muestra 16 GB de "memoria de GPU" que incluyen memoria compartida con el sistema. Para la estimación se usan los 8 GB de VRAM física.

## Modelo elegido

- **Modelo:** [VERIFICAR nombre y versión]
- **Model card:** [enlace a Hugging Face]
- **Tamaño de parámetros:** [VERIFICAR, por ejemplo 7B u 8B]
- **Tareas:** resumen y extracción de ideas en español e inglés [VERIFICAR]
- **Licencia:** [VERIFICAR]

Motivo: es el modelo más pequeño que completa la tarea de resumen con calidad aceptable en las pruebas con audios sintéticos.

## Precisión y compresión

- **Precisión:** INT4
- **Herramienta:** [optimum-cli o NNCF]
- **Comando:** [VERIFICAR comando exacto]

| Versión | Tamaño en disco | Pico de VRAM medido | Calidad del resumen |
|---|---|---|---|
| Original (FP16) | [VERIFICAR] MB | [No cabe / valor] | [Valor de referencia] |
| INT4 | [VERIFICAR] MB | [VERIFICAR] GB | [Valor medido] |

## Runtime y carga del modelo

- **Runtime:** [OpenVINO GenAI incrustado / OVMS]
- **Motivo:** [Incrustado evita exponer un servidor. OVMS sería preferible si varios clientes consumen el modelo.]
- **Dispositivo principal:** GPU
- **Dispositivo de respaldo:** CPU

## Estimación de memoria

| Concepto | Estimación | Medición |
|---|---|---|
| Pesos del modelo INT4 | 4 a 5 GB | [VERIFICAR] |
| Caché KV y contexto | 1 a 2 GB | [VERIFICAR] |
| Total VRAM | menor de 8 GB | [VERIFICAR] |

Si un audio no cabe en memoria, se divide en segmentos de `EDDER_SEGMENT_SECONDS`.

## Opción en la nube

Si la memoria no alcanza para un audio completo y la segmentación no basta, se propone usar un servicio en la nube como respaldo. Esta opción no está activa por defecto. Se documenta como excepción: el audio sale de la máquina y eso debe avisarse al usuario.

## Latencia (limitación)

- Tiempo por minuto de audio: [VERIFICAR] s
- Tiempo total del caso de demo: [VERIFICAR] s

La latencia se reporta como limitación del diseño actual.

## Hipótesis y resultado

- **Hipótesis:** "Si cambio INT8 por INT4, el pico de VRAM bajará a menos de la mitad y la calidad bajará poco."
- **Resultado:** [VERIFICAR: se cumplió o no, con cifras]
