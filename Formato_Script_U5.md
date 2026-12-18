# Tu agente local, demostrado en video
## Guion del video: Edder, agente extractor de ideas principales en audio largo

**Duración objetivo:** 6 a 7 minutos
**Repositorio:** https://github.com/ogustavolopezv/AgentExtractor

| Sección | Tema | Duración |
|---|---|---|
| 1 | Problema y afirmación local | 1:00 |
| 2 | Diseño y ajuste de hardware | 1:30 |
| 3 | Demo del agente (toma única) | 2:00 |
| 4 | Evidencia y pruebas | 1:15 |
| 5 | Riesgos y entrega | 1:15 |

---

## 1. Problema y afirmación local

### Narración
Un investigador o divulgador graba entrevistas, debates o clases de hasta dos horas. Para escribir un resumen con las ideas centrales, debe escuchar el audio completo, tomar notas y redactar. Ese proceso tarda horas por cada grabación. Subir el audio a un servicio en la nube es rápido, pero el contenido puede ser sensible, el enlace a internet puede fallar y el costo por minuto se acumula.

Edder resuelve esa brecha: transcribe el audio, extrae las ideas principales y genera un resumen revisable. Nuestra afirmación es precisa: **Edder es un agente con inferencia local y capacidad offline tras la descarga inicial de modelos (offline-capable), con arquitectura totalmente local en la fase de procesamiento.** No decimos que sea "100 % privado".

### Perfil de la máquina
- **CPU:** Intel Core i5-11400F @ 2.6 GHz (6 núcleos, 12 hilos)
- **RAM:** 16 GB (16 284 MB)
- **GPU:** NVIDIA GeForce RTX 3070, **8 GB de VRAM dedicada**
- **NPU:** no disponible. El i5-11400F no tiene NPU ni gráficos integrados.

### En pantalla
- Administrador de tareas, pestaña Rendimiento: CPU, GPU, memoria y, en su caso, la "Memoria de GPU compartida".
- Aclarar que los 16 GB de memoria GPU que muestra Windows incluyen memoria compartida con el sistema, no VRAM física.
- Archivo de audio de ejemplo sintético (por ejemplo, una conversación de dos voces generada con texto ficticio).

### Arquitectura
Totalmente local en la inferencia. Híbrida solo si se usa una nube para algún paso.

### Análisis crítico
**¿Por qué un modelo local no basta para garantizar soberanía?** Porque la ubicación del cómputo no define quién controla los datos. El modelo puede correr en la máquina y aun así el sistema descargar paquetes, enviar telemetría, usar conectores de n8n hacia servicios externos o depender de un repositorio de modelos en internet. La soberanía depende también de la política de red, de los permisos, de la cadena de suministro y de quién puede auditar el sistema.

**¿Qué datos sí salen de la máquina?** Salen las peticiones de descarga (repositorio, dependencias y modelos desde Hugging Face), las consultas DNS y cualquier llamada que el agente haga a servicios externos. El audio y las transcripciones no deberían salir si el flujo está bien diseñado, y eso lo comprobamos en la sección 4.

---

## 2. Diseño y ajuste de hardware

### Narración
Mostramos el sistema actual y el propuesto. En el sistema actual, un humano escucha, toma notas y redacta. En el propuesto, una solicitud entra como archivo de audio, pasa por transcripción, extracción de ideas, clasificación y revisión humana. Seguimos una solicitud por el diagrama.

Para el modelo elegimos el más pequeño que completa la tarea de resumen [VERIFICAR modelo exacto y su model card]. Usamos cuantización **INT4** para que quepa en los 8 GB de VRAM de la RTX 3070 con margen para el contexto.

### En pantalla
- Diagrama del flujo AS-IS y TO-BE.
- Model card del modelo en Hugging Face (mostrar licencia, tamaño y tareas soportadas).
- Comando de conversión y cuantización [VERIFICAR: `optimum-cli export openvino ...` o NNCF].
- Tamaño del modelo antes y después de la compresión, en MB.
- Archivo `HARDWARE_PLAN.md` abierto.

### Runtime y carga del modelo
- **Opción elegida:** [VERIFICAR: OpenVINO GenAI incrustado o OVMS como servidor].
- Motivo: incrustado evita un servidor expuesto y reduce superficie de red. OVMS sería preferible si varios clientes consumen el modelo a la vez.
- **Dispositivo:** GPU si el runtime la soporta; CPU como respaldo.

### Estimación de memoria
Un modelo de 7 a 8 mil millones de parámetros en INT4 ocupa aproximadamente 4 a 5 GB en pesos. El contexto y la caché KV suman más. Medimos el pico real en el monitor de recursos y lo comparamos con la estimación. Si el audio es muy largo y el contexto no cabe, el plan es trocear el audio en segmentos. Si la memoria no alcanza para una grabación completa, la opción en la nube queda como respaldo y debe documentarse como tal.

### Latencia
La latencia es una limitación real del diseño. Medimos el tiempo por minuto de audio y lo reportamos sin ocultarlo.

### Análisis crítico
**¿Qué perdiste al comprimir y cómo lo comprobaste?** Comparamos el resumen generado con el modelo original (si se pudo ejecutar) y con el comprimido, usando las mismas grabaciones sintéticas. Revisamos si se omitieron ideas centrales o si aparecieron datos inventados.

**Hipótesis:** "Si cambio la cuantización de INT8 a INT4, el uso de VRAM bajará a menos de la mitad y la calidad del resumen bajará poco."

---

## 3. Demo del agente (toma única)

### Narración
Esta es una sola toma continua. Los modelos ya están descargados; mostramos el comando de descarga, pero no esperamos la descarga en el video. Desde aquí, seguimos el README para instalar, arrancar el agente y completar la tarea principal.

### En pantalla (en una sola toma, lado a lado)
- Terminal con letra grande.
- Monitor de recursos: CPU, GPU, VRAM y RAM.
- Comandos de instalación del README.
- Comando de descarga de modelos mostrado, no ejecutado en vivo.
- Arranque del agente.
- Carga del audio de ejemplo sintético.
- Tiempo de respuesta visible en la terminal.
- Resultado final: archivo Markdown o reporte con las ideas principales.

### Herramientas y aprobación humana
Narramos qué herramientas o skills usa el agente. Si hay un paso de aprobación, lo mostramos: el agente propone el resumen y un humano confirma antes de guardarlo o publicarlo.

### Narración en vivo
Explicamos en voz alta cada decisión: por qué el agente transcribe primero, cómo decide el tamaño de los segmentos, qué criterio usa para clasificar una idea como central y en qué punto pide revisión. Narramos el porqué, no solo lo que se ve.

### Latencia
Al final de la toma mostramos: tiempo total, tiempo por minuto de audio, uso máximo de GPU y VRAM, y uso de CPU.

---

## 4. Evidencia y pruebas

### Narración
Una afirmación local se verifica con pruebas, no con confianza. Comprobamos qué puertos escucha el agente, repetimos la tarea sin red y revisamos el log de auditoría.

### Exposición de red
- Comando: `netstat -ano`.
- Resultado esperado: el servidor escucha en **127.0.0.1**, no en 0.0.0.0. Si aparece 0.0.0.0, lo señalamos como hallazgo.

### Prueba con red restringida
1. Mostramos el Wi-Fi activo.
2. Desactivamos el Wi-Fi y la conexión por cable.
3. Ejecutamos el mismo caso de la demo.
4. Mostramos que la tarea se completa sin conexión.

Si algún paso requiere internet, lo registramos como dependencia, no lo ocultamos.

### Log de auditoría
Mostramos el archivo JSON con marcas de tiempo, paso, herramienta, decisión, dispositivo y tiempo de respuesta. Aclaramos que el log no contiene el audio ni las transcripciones completas.

### Tabla de pruebas

| Categoría | Qué se verificó | Resultado | Reproducibilidad |
|---|---|---|---|
| Comportamiento | El agente completa la tarea y genera el resumen | [Completado / parcial] | [Repetir 3 veces] |
| Localidad | Sin red, la tarea se completa | [Sí / no] | [Resultado] |
| Hardware | Uso de VRAM y RAM dentro de lo declarado | [Valores medidos] | [Resultado] |
| Runtime | Dispositivo usado y versión del runtime | [OpenVINO / OVMS, GPU o CPU] | [Resultado] |

### Caso fallido y ajuste
Mostramos una ejecución que falló, por ejemplo por falta de memoria con un audio largo. Explicamos la causa, el ajuste aplicado (segmentación del audio o cambio de dispositivo) y el resultado después del ajuste.

### Conteo de componentes locales
Reportamos el conteo real, por ejemplo: "10 de 13 componentes son locales". Los componentes no locales se listan en pantalla.

### Análisis crítico
**¿Qué componentes no son locales y por qué los acepta?** Por ejemplo, la descarga inicial de modelos, las dependencias de Python o un conector de n8n que no se usó en la prueba. Cada uno se justifica o se marca como riesgo.

**¿Qué prueba no hice y qué riesgo deja eso?** Por ejemplo, no probamos con audios reales de larga duración ni con varios usuarios en paralelo. Ese vacío deja el riesgo de que el rendimiento real sea distinto al medido.

---

## 5. Riesgos y entrega

### Narración
Cerramos con los riesgos, una mitigación y la decisión de liberación.

### Matriz de riesgos
Llenamos la matriz con la lista de evaluación de riesgos. Cada riesgo tiene probabilidad, impacto y mitigación.

### Mitigación con antes y después
Implementamos una mitigación y la medimos con los mismos casos. Ejemplo: restringir la salida de red a una lista de dominios permitidos.

| Métrica | Antes | Después |
|---|---|---|
| Conexiones salientes no autorizadas | [Valor] | [Valor] |
| Tarea completada | [Sí / no] | [Sí / no] |
| Tiempo de respuesta | [Valor] | [Valor] |

### SBOM y empaquetado
- Generamos el SBOM y mostramos el archivo.
- Elegimos el empaquetado: [zip / Docker / pip / GitHub / Hugging Face].
- Verificamos el paquete con hash o checksum.
- Instalamos el paquete en una carpeta limpia y ejecutamos el arranque.

### Políticas
- **Bloqueado:** lo que no se puede cambiar sin revisión (por ejemplo, enlace a 127.0.0.1, log de auditoría).
- **Ajustable:** lo que el usuario configura (por ejemplo, rutas de modelos, tamaño de segmento).

Mostramos ambos archivos de política en pantalla.

### SOVEREIGNTY.md
Mostramos el archivo con la revisión de soberanía y la decisión de liberación.

### Análisis crítico
**¿La decisión de liberación se basa en evidencia o en confianza?** Se basa en evidencia en los puntos que se midieron (puertos, red restringida, log, checksum) y en confianza en los que no se probaron (por ejemplo, la seguridad de las dependencias de terceros).

**¿Qué impediría liberar este agente en un entorno real?** Falta de pruebas con audios reales, ausencia de revisión de seguridad de terceros, y falta de una política de retención para las transcripciones.

### Aprendizajes
1. [Aprendizaje 1: por ejemplo, el dispositivo de inferencia cambia la latencia más que el tamaño del modelo.]
2. [Aprendizaje 2: por ejemplo, la prueba sin red encontró una dependencia que no estaba documentada.]

### Limitación
[Limitación principal: por ejemplo, la calidad del resumen depende del idioma y del tipo de audio, y no se evaluó con audios reales.]

---

## Cierre del video

Edder corre en una máquina de escritorio con RTX 3070 y 16 GB de RAM. Es offline-capable tras la descarga de modelos y su inferencia es local. Lo que sí podemos demostrar es lo que medimos. Lo que no podemos garantizar todavía se lista como limitación.

---

## Entrega
- Video MP4 o enlace no listado.
- Repositorio con README, `env_example` y SBOM. Sin modelos, sin `.env`, sin llaves ni logs con datos protegidos.
- El README indica dónde descargar los modelos.
- Carpeta en la LMS con su ID o nombre.
