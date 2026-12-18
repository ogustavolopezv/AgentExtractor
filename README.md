# Edder: agente extractor de ideas principales en audio largo

Edder transcribe grabaciones largas y genera un resumen con las ideas principales. La inferencia se ejecuta de forma local. Tras descargar los modelos, el agente puede funcionar sin internet (offline-capable).

> Edder no es "100 % privado". Consulta [SOVEREIGNTY.md](SOVEREIGNTY.md) para ver qué sale de la máquina y qué no.

## Requisitos

- Windows 10/11 o Linux
- Python 3.11 o superior
- 16 GB de RAM (mínimo recomendado)
- GPU NVIDIA con 8 GB de VRAM (probado con RTX 3070). Puede ejecutarse en CPU con menor velocidad.

## Instalación

1. Clona el repositorio:

   ```bash
   git clone https://github.com/ogustavolopezv/AgentExtractor.git
   cd AgentExtractor
   ```

2. Instala las dependencias [VERIFICAR comando real]:

   ```bash
   uv sync
   ```

3. Copia la configuración de ejemplo:

   ```bash
   cp env_example .env
   ```

   Edita `.env` solo si necesitas cambiar rutas. Nunca subas `.env` al repositorio.

## Descarga de modelos

Los modelos no están incluidos en el repositorio. Descárgalos antes de usar el agente:

```bash
[VERIFICAR comando real, por ejemplo: optimum-cli export openvino --model <modelo> --weight-format int4 models/<modelo>-int4]
```

La model card y el tamaño de cada modelo están en [HARDWARE_PLAN.md](HARDWARE_PLAN.md).

## Ejecución

```bash
[VERIFICAR comando real, por ejemplo: uv run edder procesar ruta/al/audio.wav]
```

El resultado se guarda en `output/` como archivo Markdown. El registro de auditoría queda en `logs/audit.jsonl`.

## Red y seguridad

- El servidor escucha en `127.0.0.1` por defecto y no se expone a la red local.
- La salida de red está restringida a los dominios permitidos definidos en `config/policy.yaml`.
- Los logs no incluyen audio ni transcripciones completas.

## Verificación del paquete

Antes de instalar un paquete descargado, compara su hash SHA-256 con el publicado en la sección de releases:

```bash
[VERIFICAR: sha256sum Edder-x.y.z.zip  (Linux)  o  Get-FileHash Edder-x.y.z.zip  (Windows PowerShell)]
```

## Limitaciones

- La calidad del resumen depende del idioma y del tipo de audio.
- La latencia es alta en audios de más de 60 minutos sin segmentación.
- No se han probado audios reales de larga duración con varios usuarios.

## Licencia

[VERIFICAR licencia]
