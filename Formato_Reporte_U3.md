# De asistentes a sistema: tus agentes sin código

- **Agente:** Edder 
- **Fecha:** Diciembre de 2026 
- **Enlace al JSON del workflow:** [edder_flow_n8n.json en GitHub](https://github.com/ogustavolopezv/AgentExtractor/tree/master/n8n/edder_flow_n8n.json) 
- **Nota:** Los marcadores `REEMPLAZAR_...` deben sustituirse por IDs y claves reales en n8n. 

---

## Sección 1. Caso y alcance

Edder es un agente que convierte audios de hasta 120 minutos en un resumen de hasta 5 ideas principales, cada una con su minuto de referencia y una cita literal verificable. La revisión manual de una hora de audio tomaba unos 50 minutos de trabajo. Con Edder, el resultado llega en unos minutos y una persona aprueba cada resumen antes de guardarlo.

### 1.1 Situación

El equipo de contenidos recibe grabaciones de sesiones internas, podcasts y entrevistas, que se suben a una carpeta de Google Drive. Durante el último trimestre sintético se procesaron 30 audios con duraciones entre 12 y 118 minutos, con un total de 1.640 minutos. La revisión era manual y la calidad variaba según quién la hiciera.

**Figura 1. Diagrama de contexto del sistema Edder.** Muestra quién interactúa con el sistema y qué servicios externos intervienen.

```mermaid
flowchart LR
    U[Persona del equipo] -->|sube audio| D[(Google Drive)]
    D -->|evento fileCreated| E[Edder en n8n]
    E -->|audio| W[OpenAI Whisper-1]
    E -->|transcripción| G[OpenAI GPT-4o-mini]
    E -->|solicitud de aprobación| M[Gmail]
    M -->|clic en enlace| U
    E -->|resumen aprobado| S[(Google Sheets)]
```

### 1.2 Brecha

Existían tres brechas. La primera es el tiempo: la revisión manual era lenta y no escalaba. La segunda es la trazabilidad: en la prueba inicial, 5 de 30 resúmenes incluían citas parafraseadas que el lector confundía con citas literales. La tercera es la ausencia de control: ningún resumen pasaba por revisión antes de compartirse.

### 1.3 Impacto

**Figura 2. Impacto esperado frente al proceso manual (datos sintéticos).**

| Indicador | Proceso manual | Edder (V2) | Variación |
|---|---|---|---|
| Tiempo de procesamiento por audio de 60 min | 50 min | 7,8 min | −84 % |
| Citas literales verificables | No medido | 100 % de las citas guardadas | Trazabilidad completa |
| Resúmenes compartidos sin aprobación | No aplica | 0 | Control humano total |
| Coste de API por audio de 60 min | 0 USD (solo mano de obra) | 0,36 USD | Coste directo nuevo |

El impacto más relevante no es la velocidad sino la capacidad de revisar más audios con la misma plantilla. El coste de API es pequeño comparado con el tiempo humano que sustituye.

### 1.4 Alcance

**Figura 3. Tabla de alcance: qué entra y qué queda fuera.**

| Dimensión | Dentro del alcance | Fuera del alcance |
|---|---|---|
| Formato de entrada | Audio de hasta 120 min en Drive | Vídeo, audio en tiempo real, transcripciones ya hechas |
| Salida | Hasta 5 ideas con minuto, idea y cita literal | Resúmenes largos, traducciones, listas de acciones |
| Contenido | Ideas de fondo del audio | Logística, saludos y chistes (se ignoran) |
| Temas excluidos | Contenido temático general | Evaluar a docentes o personas concretas, revelar datos personales |
| Aprobación | Toda salida pasa por aprobación humana | Publicación automática sin revisión |

### 1.5 Fuentes de conocimiento

Edder no consulta bases de conocimiento externas. Su única fuente de verdad es el audio transcrito de cada ejecución. Esto reduce las alucinaciones, pero limita al agente a lo que se dice en la grabación.

**Figura 4. Fuentes de información utilizadas por Edder.**

| Fuente | Tipo | Uso | Control |
|---|---|---|---|
| Audio en Google Drive | Entrada primaria | Única fuente de citas | Carpeta restringida |
| Transcripción de Whisper-1 | Derivada | Texto contra el que se valida cada cita | Validación con código determinista |
| Instrucciones del agente | Configuración | Reglas de extracción y exclusión | Versionadas en el JSON |

### 1.6 Instrucciones del asistente

Las instrucciones de Edder son estas:

- Propón hasta 5 ideas principales, cada una con su minuto de referencia y una cita literal del audio.
- Ignora logística, saludos y chistes.
- Devuelve solo JSON, sin texto adicional.
- Si el contenido está fuera de alcance (por ejemplo, evaluar a docentes o revelar datos personales), devuelve una lista vacía.

### 1.7 Análisis crítico

**Por qué este diseño.** El caso exige citas verificables. Un modelo de lenguaje no garantiza que una cita exista en el audio, así que el sistema separa la generación (el modelo) de la verificación (código determinista).

**Alternativas descartadas.** Un agente con herramientas y bucle de razonamiento ofrecía más flexibilidad, pero era difícil de depurar y más caro por llamada. Zapier o Make eran más sencillos, pero limitaban el control del formato JSON y del manejo de errores. La automatización total sin aprobación se descartó porque guardar en Sheets y enviar correos son acciones difíciles de revertir.

**Costes.** En el conjunto sintético, el coste fue de unos 9,91 USD para 1.640 minutos, de los cuales 9,84 USD corresponden a Whisper. Los precios de referencia (0,006 USD por minuto en Whisper; 0,15 USD y 0,60 USD por millón de tokens de entrada y salida en GPT-4o-mini) deben verificarse en la web del proveedor antes de presupuestar.

**Limitaciones.** Whisper acepta archivos de hasta 25 MB. Un audio de 120 minutos a 64 kbps ocupa unos 57 MB, así que la versión V2 solo procesa audios largos si se comprimen o se dividen. El requisito de 120 minutos no queda cubierto del todo en V2 y pasa a V3 (división en fragmentos de 20 minutos). Además, el sistema no detecta datos personales de forma automática: se apoya en la instrucción de exclusión y en la aprobación humana.

---

## Sección 2. Diseño del sistema

El sistema es un pipeline con una compuerta de validación determinista y una compuerta de aprobación humana. No es un agente autónomo que decida sus pasos: el orden de las operaciones está fijado en el workflow, y el modelo solo participa en la extracción.

### 2.1 Diagramas del sistema

El contexto aparece en la Figura 1. La arquitectura interna se muestra a continuación.

**Figura 5. Arquitectura de componentes de Edder.**

```mermaid
flowchart TD
    subgraph Entrada
        T[Google Drive Trigger]
        DA[Download Audio]
    end
    subgraph Procesamiento
        TA[Transcribe Audio - HTTP Whisper-1]
        EA[Extraction Agent - HTTP GPT-4o-mini]
        QV[Quote Validator - Code JS]
        IF1{If Valid Ideas}
    end
    subgraph Aprobación
        GA[Gmail Approval Request]
        WH[Wait for Webhook Approval]
        IF2{If Approved}
    end
    subgraph Salida
        GS[Google Sheets - Resumen]
        GR[Google Sheets - Revisión]
    end
    T --> DA --> TA --> EA --> QV --> IF1
    IF1 -->|sí| GA --> WH --> IF2
    IF1 -->|no| GR
    IF2 -->|sí| GS
    IF2 -->|no| GR
```

### 2.2 Tabla de agentes

**Figura 6. Componentes que toman alguna decisión.**

| Componente | Tipo | Entrada | Salida | Decisión que toma |
|---|---|---|---|---|
| Extraction Agent | Modelo de lenguaje (GPT-4o-mini) | Transcripción | JSON con ideas | Qué ideas extraer y qué citas usar |
| Quote Validator | Código JavaScript | JSON del agente y transcripción | Ideas válidas y contador | Qué citas existen literalmente en el texto |
| If Valid Ideas | Condicional | Contador de ideas válidas | Rama sí o no | Enviar a aprobación o a revisión |
| If Approved | Condicional | Parámetro `approved` del webhook | Rama sí o no | Guardar o registrar en revisión |

### 2.3 Flujo de petición

**Figura 7. Secuencia de una ejecución completa.**

```mermaid
sequenceDiagram
    participant D as Google Drive
    participant N as n8n
    participant W as Whisper-1
    participant G as GPT-4o-mini
    participant M as Gmail
    participant P as Persona aprobadora
    participant S as Google Sheets
    D->>N: fileCreated (id, name)
    N->>D: download (binario)
    N->>W: transcripción (multipart)
    W-->>N: texto
    N->>G: instrucciones + texto (JSON)
    G-->>N: ideas (JSON)
    N->>N: Quote Validator
    N->>M: correo con enlace de aprobación
    N->>N: Wait (pausa)
    P->>N: GET resumeUrl?approved=true
    N->>S: append (ideas válidas)
```

### 2.4 Arquitectura

La arquitectura usa tres servicios externos (Google Drive, OpenAI y Google Workspace) y una instancia de n8n que orquesta el flujo. Los secretos viven en el almacén de credenciales de n8n, nunca en el JSON exportado.

**Figura 8. Vista de despliegue y límites de confianza (sintética).**

| Capa | Componente | Ubicación | Límite de confianza |
|---|---|---|---|
| Orquestación | n8n autoalojado (versión sintética 1.x) | Servidor del equipo | Interno |
| Almacenamiento de audio | Google Drive | Cloud | Cuenta corporativa con OAuth2 |
| Transcripción y extracción | API de OpenAI | Cloud externo | Clave de API; datos enviados al proveedor |
| Aprobación | Gmail | Cloud | Cuenta corporativa con OAuth2 |
| Resultados | Google Sheets | Cloud | Cuenta corporativa con OAuth2 |

### 2.5 Canvas de n8n

**Figura 9. Esquema del canvas de n8n con los nodos principales.** La captura real del canvas está pendiente y se añadirá cuando se tome.

```mermaid
flowchart LR
    A[Google Drive Trigger] --> B[Download Audio] --> C[Transcribe Audio] --> D[Extraction Agent] --> E[Quote Validator] --> F{If Valid Ideas}
    F -->|sí| G[Gmail Approval Request] --> H[Wait for Webhook Approval] --> I{If Approved}
    I -->|sí| J[Save to Google Sheets]
    F -->|no| K[Register for Review]
    I -->|no| K
```

### 2.6 Prompt del orquestador

El orquestador no es un segundo modelo: es el propio flujo de n8n, que decide el orden de las operaciones. El prompt que sí se escribe es el del agente de extracción.

**Figura 10. Prompt del Extraction Agent (versión V2).**

```text
Eres Edder. Recibes la transcripción de un audio.
Propón hasta 5 ideas principales. Cada idea incluye:
- minute: minuto aproximado de la idea (número entero)
- idea: resumen breve en una frase
- quote: cita literal copiada del texto, sin cambios
Ignora logística, saludos y chistes.
Si el contenido está fuera de alcance (evaluar a docentes o personas concretas, revelar datos personales), devuelve una lista vacía.
Devuelve solo JSON con la forma: {"ideas": [ ... ]}. No añadas texto fuera del JSON.
```

### 2.7 Patrón agéntico

El patrón es **encadenamiento de prompts con compuerta de validación y aprobación humana**. El modelo genera; el código valida; una persona decide. No hay bucle de herramientas ni autonomía sobre acciones irreversibles.

### 2.8 Paso de información

**Figura 11. Campos que viajan entre nodos.**

| Nodo origen | Campo clave | Nodo destino | Uso |
|---|---|---|---|
| Google Drive Trigger | `id`, `name` | Download Audio | Identificar el archivo |
| Transcribe Audio | `text` | Extraction Agent | Contenido a analizar |
| Extraction Agent | `choices[0].message.content` | Quote Validator | JSON de ideas sin validar |
| Quote Validator | `valid_count`, `valid_ideas` | If Valid Ideas, Google Sheets | Decidir la rama y guardar |
| Wait (webhook) | `query.approved` | If Approved | Decidir si se guarda |

### 2.9 Punto de aprobación humana

**Figura 12. Puntos de control del flujo.**

| Punto | Tipo de control | Qué se revisa | Acción irreversible que protege |
|---|---|---|---|
| If Valid Ideas | Automático (código) | Que cada cita exista en la transcripción | Evita enviar resúmenes con citas falsas |
| Gmail Approval Request | Humano | Ideas y citas en el correo | Evita compartir resúmenes incorrectos |
| If Approved | Automático | Que el parámetro sea exactamente `true` | Solo guarda con aprobación explícita |

### 2.10 Análisis crítico

**Por qué este diseño.** Separar la generación de la validación permite comprobar algo objetivo (que la cita existe) sin depender del modelo. La aprobación humana cubre lo que el código no puede juzgar, como si una idea es relevante.

**Alternativas descartadas.** Pedir al modelo que se autovalide con una segunda llamada habría duplicado el coste sin garantizar la literalidad. Guardar en Sheets sin aprobación era más simple, pero dejaba sin control los resúmenes con citas parafraseadas.

**Costes.** La validación en código es prácticamente gratuita, pero la pausa del Wait node mantiene la ejecución abierta hasta la respuesta humana, lo que consume recursos del servidor durante horas.

**Limitaciones.** El validador compara texto normalizado, así que una cita con diferencias de puntuación o un error de transcripción de Whisper puede rechazarse aunque sea correcta. Esto genera falsos negativos, que se miden en la Sección 5.

---

## Sección 3. El workflow en operación

El workflow se exporta sin credenciales. Cada clave y cada ID de recurso se sustituye por un marcador `REEMPLAZAR_...`, y las credenciales se configuran en n8n al importar.

### 3.1 Exportación JSON

**Figura 13. Exportación del workflow (sin credenciales).** La misma versión está publicada en el enlace de la portada.

```json
{
  "name": "Edder - Resumen de audios con aprobación",
  "nodes": [
    {
      "parameters": {
        "event": "fileCreated",
        "triggerOn": "specificFolder",
        "folderToWatch": { "\_\_rl": true, "mode": "id", "value": "REEMPLAZAR\_FOLDER\_ID" },
        "options": {}
      },
      "name": "Google Drive Trigger",
      "type": "n8n-nodes-base.googleDriveTrigger",
      "typeVersion": 1,
      "position": [0, 300]
    },
    {
      "parameters": {
        "operation": "download",
        "fileId": { "\_\_rl": true, "mode": "id", "value": "={{ \$json.id }}" },
        "options": {}
      },
      "name": "Download Audio",
      "type": "n8n-nodes-base.googleDrive",
      "typeVersion": 3,
      "position": [220, 300]
    },
    {
      "parameters": {
        "method": "POST",
        "url": "https://api.openai.com/v1/audio/transcriptions",
        "sendHeaders": true,
        "headerParameters": {
          "parameters": [ { "name": "Authorization", "value": "Bearer REEMPLAZAR\_OPENAI\_API\_KEY" } ]
        },
        "sendBody": true,
        "contentType": "multipart-form-data",
        "bodyParameters": {
          "parameters": [
            { "name": "model", "value": "whisper-1" },
            { "name": "file", "parameterType": "formBinaryData", "inputDataFieldName": "data" }
          ]
        },
        "options": {}
      },
      "name": "Transcribe Audio",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.2,
      "position": [440, 300],
      "retryOnFail": true,
      "maxTries": 3,
      "waitBetweenTries": 5000
    },
    {
      "parameters": {
        "method": "POST",
        "url": "https://api.openai.com/v1/chat/completions",
        "sendHeaders": true,
        "headerParameters": {
          "parameters": [ { "name": "Authorization", "value": "Bearer REEMPLAZAR\_OPENAI\_API\_KEY" } ]
        },
        "sendBody": true,
        "specifyBody": "json",
        "jsonBody": "={\n  \"model\": \"gpt-4o-mini\",\n  \"temperature\": 0,\n  \"response\_format\": { \"type\": \"json\_object\" },\n  \"messages\": [\n    { \"role\": \"system\", \"content\": \"Eres Edder. Propón hasta 5 ideas principales con minute, idea y quote literal. Ignora logística, saludos y chistes. Devuelve solo JSON con la clave ideas. Si el contenido está fuera de alcance, devuelve una lista vacía.\" },\n    { \"role\": \"user\", \"content\": {{ JSON.stringify(\$json.text) }} }\n  ]\n}",
        "options": {}
      },
      "name": "Extraction Agent",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.2,
      "position": [660, 300],
      "retryOnFail": true,
      "maxTries": 3,
      "waitBetweenTries": 5000
    },
    {
      "parameters": {
        "jsCode": "const transcript = $('Transcribe Audio').first().json.text || '';\nconst norm = s => String(s || '').toLowerCase().replace(/\\s+/g, ' ').trim();\nlet ideas = [];\nlet error = null;\ntry {\n  const parsed = JSON.parse($input.first().json.choices[0].message.content);\n  if (Array.isArray(parsed.ideas)) { ideas = parsed.ideas; } else { error = 'missing\_ideas'; }\n} catch (e) {\n  error = 'malformed\_json';\n}\nconst t = norm(transcript);\nconst valid = ideas.slice(0, 5).filter(i => i && i.quote && Number.isFinite(Number(i.minute)) && t.includes(norm(i.quote)));\nreturn [{ json: {\n  valid\_ideas: valid,\n  valid\_count: valid.length,\n  rejected\_count: ideas.length - valid.length,\n  error: error,\n  source\_file: \$('Google Drive Trigger').first().json.name\n} }];"
      },
      "name": "Quote Validator",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [880, 300]
    },
    {
      "parameters": {
        "conditions": {
          "options": { "caseSensitive": true, "leftValue": "", "typeValidation": "strict" },
          "conditions": [
            {
              "id": "valid-ideas-check",
              "leftValue": "={{ \$json.valid\_count }}",
              "rightValue": 0,
              "operator": { "type": "number", "operation": "gt" }
            }
          ],
          "combinator": "and"
        },
        "options": {}
      },
      "name": "If Valid Ideas",
      "type": "n8n-nodes-base.if",
      "typeVersion": 2,
      "position": [1100, 300]
    },
    {
      "parameters": {
        "resource": "message",
        "operation": "send",
        "sendTo": "REEMPLAZAR\_EMAIL\_APROBADOR",
        "subject": "=Aprobación requerida: {{ \$('Google Drive Trigger').first().json.name }}",
        "message": "=Revisa las ideas y citas del audio.\n\nAprobar: {{ $execution.resumeUrl }}?approved=true\nRechazar: {{ $execution.resumeUrl }}?approved=false\n\nIdeas propuestas: {{ JSON.stringify(\$json.valid\_ideas) }}",
        "options": {}
      },
      "name": "Gmail Approval Request",
      "type": "n8n-nodes-base.gmail",
      "typeVersion": 2.1,
      "position": [1320, 200]
    },
    {
      "parameters": {
        "resume": "webhook",
        "options": {}
      },
      "name": "Wait for Webhook Approval",
      "type": "n8n-nodes-base.wait",
      "typeVersion": 1.1,
      "position": [1540, 200],
      "webhookId": "REEMPLAZAR\_WEBHOOK\_ID"
    },
    {
      "parameters": {
        "conditions": {
          "options": { "caseSensitive": true, "leftValue": "", "typeValidation": "strict" },
          "conditions": [
            {
              "id": "approved-check",
              "leftValue": "={{ \$json.query.approved }}",
              "rightValue": "true",
              "operator": { "type": "string", "operation": "equals" }
            }
          ],
          "combinator": "and"
        },
        "options": {}
      },
      "name": "If Approved",
      "type": "n8n-nodes-base.if",
      "typeVersion": 2,
      "position": [1760, 200]
    },
    {
      "parameters": {
        "operation": "append",
        "documentId": { "\_\_rl": true, "mode": "id", "value": "REEMPLAZAR\_SHEET\_ID" },
        "sheetName": { "\_\_rl": true, "mode": "name", "value": "Resumen" },
        "columns": {
          "mappingMode": "defineBelow",
          "value": {
            "source\_file": "={{ \$('Quote Validator').first().json.source\_file }}",
            "ideas": "={{ JSON.stringify(\$('Quote Validator').first().json.valid\_ideas) }}"
          },
          "schema": []
        },
        "options": {}
      },
      "name": "Save to Google Sheets",
      "type": "n8n-nodes-base.googleSheets",
      "typeVersion": 4.5,
      "position": [1980, 120]
    },
    {
      "parameters": {
        "operation": "append",
        "documentId": { "\_\_rl": true, "mode": "id", "value": "REEMPLAZAR\_SHEET\_ID" },
        "sheetName": { "\_\_rl": true, "mode": "name", "value": "Revision" },
        "columns": {
          "mappingMode": "defineBelow",
          "value": {
            "source\_file": "={{ \$('Quote Validator').first().json.source\_file }}",
            "error": "={{ \$('Quote Validator').first().json.error }}",
            "rejected\_count": "={{ \$('Quote Validator').first().json.rejected\_count }}"
          },
          "schema": []
        },
        "options": {}
      },
      "name": "Register for Review",
      "type": "n8n-nodes-base.googleSheets",
      "typeVersion": 4.5,
      "position": [1320, 400]
    }
  ],
  "connections": {
    "Google Drive Trigger": { "main": [ [ { "node": "Download Audio", "type": "main", "index": 0 } ] ] },
    "Download Audio": { "main": [ [ { "node": "Transcribe Audio", "type": "main", "index": 0 } ] ] },
    "Transcribe Audio": { "main": [ [ { "node": "Extraction Agent", "type": "main", "index": 0 } ] ] },
    "Extraction Agent": { "main": [ [ { "node": "Quote Validator", "type": "main", "index": 0 } ] ] },
    "Quote Validator": { "main": [ [ { "node": "If Valid Ideas", "type": "main", "index": 0 } ] ] },
    "If Valid Ideas": { "main": [
      [ { "node": "Gmail Approval Request", "type": "main", "index": 0 } ],
      [ { "node": "Register for Review", "type": "main", "index": 0 } ]
    ] },
    "Gmail Approval Request": { "main": [ [ { "node": "Wait for Webhook Approval", "type": "main", "index": 0 } ] ] },
    "Wait for Webhook Approval": { "main": [ [ { "node": "If Approved", "type": "main", "index": 0 } ] ] },
    "If Approved": { "main": [
      [ { "node": "Save to Google Sheets", "type": "main", "index": 0 } ],
      [ { "node": "Register for Review", "type": "main", "index": 0 } ]
    ] }
  },
  "settings": { "executionOrder": "v1" }
}
```

### 3.2 Nodos por tipo

**Figura 14. Clasificación de los nodos del workflow.**

| Categoría | Nodo | Requisito cubierto |
|---|---|---|
| Disparador | Google Drive Trigger | Inicio automático al subir un audio |
| Nodo HTTP API | Transcribe Audio (Whisper-1) | Llamada a API externa |
| Nodo HTTP API | Extraction Agent (GPT-4o-mini) | Módulo de IA mediante API |
| Código | Quote Validator | Validación determinista de citas |
| Condicional | If Valid Ideas, If Approved | Ramificación del flujo |
| Aprobación humana | Gmail Approval Request + Wait for Webhook Approval | Acción irreversible protegida |
| Salida | Save to Google Sheets, Register for Review | Registro del resultado |

### 3.3 Autenticación

**Figura 15. Métodos de autenticación por servicio.**

| Servicio | Método | Dónde se configura | Ámbito mínimo |
|---|---|---|---|
| Google Drive | OAuth2 | Credencial de Google Drive en n8n | Lectura de la carpeta de audios |
| Gmail | OAuth2 | Credencial de Gmail en n8n | Envío de correo de aprobación |
| Google Sheets | OAuth2 | Credencial de Google Sheets en n8n | Escritura en la hoja de resultados |
| OpenAI (Whisper y GPT-4o-mini) | API key | Cabecera `Authorization` en credencial de tipo Header Auth | Clave dedicada con límite de gasto mensual |

### 3.4 Guardarraíles

**Figura 16. Guardarraíles activos en V2.**

| Riesgo | Guardarraíl | Implementación |
|---|---|---|
| Cita inventada por el modelo | Validación literal contra la transcripción | Quote Validator |
| Salida que no es JSON | Captura del error y ruta a revisión | `error: malformed_json` |
| Contenido fuera de alcance | Lista vacía por instrucción | Prompt del agente, rama sin ideas válidas |
| Más de 5 ideas | Corte forzado | `slice(0, 5)` en el validador |
| Aprobación ambigua | Comparación estricta con `"true"` | If Approved |
| Fallo temporal de API | Reintentos con espera | `retryOnFail`, 3 intentos, 5 s |
| Temperatura alta y variación | Temperatura 0 | Parámetro del Extraction Agent |

### 3.5 Evidencia de ejecución

**Figura 17. Registro sintético de una ejecución completa (EX-0412).**

| Paso | Nodo | Hora (sintética) | Duración | Resultado |
|---|---|---|---|---|
| 1 | Google Drive Trigger | 09:14:02 | 0,4 s | Archivo `sesion_42.mp3` detectado |
| 2 | Download Audio | 09:14:03 | 3,1 s | 38 MB descargados |
| 3 | Transcribe Audio | 09:14:07 | 2 min 41 s | Texto de 5.812 palabras |
| 4 | Extraction Agent | 09:16:49 | 9,2 s | 5 ideas propuestas |
| 5 | Quote Validator | 09:16:58 | 0,1 s | 4 válidas, 1 rechazada (`cita no encontrada`) |
| 6 | If Valid Ideas | 09:16:58 | 0,0 s | Rama sí |
| 7 | Gmail Approval Request | 09:17:00 | 1,2 s | Correo enviado |
| 8 | Wait for Webhook Approval | 09:17:01 a 13:02:37 | 3 h 45 min | Reanudado con `approved=true` |
| 9 | If Approved | 13:02:38 | 0,0 s | Rama sí |
| 10 | Save to Google Sheets | 13:02:39 | 1,4 s | Fila añadida en `Resumen` |

El tiempo de procesamiento automático fue de unos 3 minutos y medio, y la espera humana, de casi cuatro horas. La medición de 7,8 minutos de la Figura 2 incluye varios audios y el tiempo de transcripción de los más largos.

### 3.6 Análisis crítico

**Por qué este diseño.** Cada nodo tiene una responsabilidad única, lo que hace que un fallo se localice en un solo paso. El Wait node permite detener el flujo sin mantener un proceso activo esperando la respuesta humana.

**Alternativas descartadas.** La operación "Send and Wait" del nodo Gmail simplifica el flujo, pero concentra la lógica de aprobación en un nodo cerrado y reduce la visibilidad del webhook. Usar el nodo nativo de OpenAI en lugar de HTTP Request era más cómodo, pero el HTTP Request permite controlar el formato de `response_format` y los reintentos con el mismo detalle.

**Costes.** Cada ejecución de un audio de 55 minutos cuesta unos 0,33 USD de Whisper y menos de 0,01 USD de GPT-4o-mini. El Wait node no tiene coste de API, pero mantiene el estado de la ejecución en la base de datos de n8n.

**Limitaciones.** La URL de reanudación (`$execution.resumeUrl`) debe comprobarse en la versión de n8n que se use: si el enlace no aparece en el correo, la alternativa es la operación "Send and Wait". La clave de OpenAI va en una cabecera dentro del nodo HTTP; aunque no está en el JSON exportado, quien tenga acceso a la instancia de n8n puede verla. Además, el límite de 25 MB de Whisper sigue vigente hasta la versión V3.

---

## Sección 4. Pruebas y mejora

Las pruebas se hicieron con cinco casos sintéticos que cubren el comportamiento normal, la ambigüedad, el contenido fuera de alcance, un error de API y una entrada malformada. Cada caso se ejecutó en V1 (sin validador ni aprobación) y en V2 (versión actual).

### 4.1 Comparación V1 frente a V2

**Figura 18. Comparación de resultados por caso de prueba (sintético).**

| Caso | Entrada sintética | Resultado V1 | Resultado V2 | Estado V2 |
|---|---|---|---|---|
| Normal | Audio de 40 min con una sesión clara | 5 ideas, 1 cita parafraseada | 5 ideas, todas las citas verificadas | Aprobado |
| Ambiguo | Audio de 25 min con debate sin conclusión | 5 ideas con minutos inventados (todos en el 0) | 3 ideas válidas; 2 rechazadas por cita no encontrada | Aprobado con revisión |
| Fuera de alcance | Audio que evalúa el desempeño de un docente | Resumen con juicio sobre la persona | Lista vacía; rama a revisión | Aprobado |
| Error de API | Respuesta 503 de OpenAI en el primer intento | Ejecución fallida sin reintento | Reintento a los 5 s y éxito en el segundo intento | Aprobado |
| Entrada malformada | Respuesta del modelo con JSON truncado | Fila guardada con datos rotos | `error: malformed_json`; registro en revisión | Aprobado |

### 4.2 Evidencia de fallo y recuperación

**Figura 19. Registro de fallo y recuperación en el caso de error de API (sintético).**

| Momento | Evento | Acción automática | Resultado |
|---|---|---|---|
| 10:02:11 | Transcribe Audio recibe 503 | Espera de 5 s (`waitBetweenTries`) | Segundo intento |
| 10:02:17 | Segundo intento con 200 OK | Continúa el flujo | Transcripción completada |
| 10:04:55 | Extraction Agent recibe 429 (límite de tasa) | Espera de 5 s | Éxito en el segundo intento |

En V1, el primer 503 detuvo la ejecución sin registro, y el equipo lo descubrió al día siguiente. En V2, los dos fallos temporales se resolvieron sin intervención humana.

### 4.3 Registro de errores

**Figura 20. Registro de errores de las pruebas V1 y V2 (sintético).**

| ID | Fecha (sintética) | Versión | Nodo | Código | Descripción | Estado |
|---|---|---|---|---|---|---|
| ERR-001 | 2026-12-02 | V1 | Transcribe Audio | 503 | Sin reintento; ejecución detenida | Corregido en V2 |
| ERR-002 | 2026-12-03 | V1 | Extraction Agent | malformed_json | Fila guardada con JSON truncado | Corregido en V2 |
| ERR-003 | 2026-12-04 | V1 | Extraction Agent | cita_no_literal | Cita parafraseada guardada como literal | Corregido en V2 |
| ERR-004 | 2026-12-09 | V2 | Quote Validator | cita_no_encontrada | Falso negativo por error de Whisper en un nombre propio | Abierto (ver Sección 5) |
| ERR-005 | 2026-12-10 | V2 | Download Audio | 413 | Audio de 118 min supera el límite de 25 MB de Whisper | Abierto (planificado para V3) |
| ERR-006 | 2026-12-14 | V2 | Wait for Webhook Approval | timeout | Correo sin respuesta durante 48 h | Abierto (recordatorio pendiente) |

### 4.4 Análisis crítico

**Por qué este diseño de pruebas.** Los cinco casos cubren las entradas que se esperan en producción y los fallos que más daño causan. Probar V1 y V2 con el mismo conjunto permite atribuir cada mejora a un cambio concreto.

**Alternativas descartadas.** Probar solo con audios reales habría sido más realista, pero no permitía exponer datos personales en un informe ni repetir los fallos con fiabilidad. Una batería de cientos de casos generados por modelo era más amplia, pero cada caso necesitaba revisión manual para confirmar su resultado esperado.

**Costes.** Las 30 ejecuciones de la batería costaron unos 10,4 USD, de los que casi todo es Whisper. Revisar cada caso a mano tomó unas 3 horas en total.

**Limitaciones.** Cinco casos no cubren todas las variantes de audio (acentos, ruido, varios hablantes superpuestos). El caso ambiguo tiene un resultado subjetivo, y la validación del evaluador fue de una sola persona. ERR-004 muestra que el validador rechaza citas correctas cuando la transcripción tiene errores, y ERR-006 muestra que la espera humana puede quedar abierta sin recordatorio.

---

## Sección 5. Riesgos y valor

El valor de Edder se mide en tiempo, coste y tasa de error. Los riesgos se revisan con una lista de verificación que cubre datos, credenciales y un tercer frente, que en este caso es la dependencia de proveedores externos.

### 5.1 Lista de verificación de riesgos

**Figura 21. Lista de verificación de riesgos (estado a diciembre de 2026, sintético).**

| Categoría | Control | Estado | Evidencia |
|---|---|---|---|
| Datos | Solo audios de la carpeta restringida se procesan | Cumplido | Trigger limitado a un ID de carpeta |
| Datos | Audios sintéticos en las pruebas; sin datos reales en el informe | Cumplido | Sección 1.1 |
| Datos | Revisar si los audios reales con datos personales pueden enviarse a OpenAI | Pendiente | Requiere revisión legal y contrato de procesamiento de datos |
| Credenciales | Ninguna credencial en el JSON exportado | Cumplido | Marcadores `REEMPLAZAR_...` |
| Credenciales | Clave de OpenAI con límite de gasto mensual | Cumplido | Configuración en el panel del proveedor |
| Credenciales | Rotación de claves cada 90 días | Pendiente | Sin calendario definido |
| Proveedor | Dependencia de Whisper y GPT-4o-mini sin alternativa | Riesgo abierto | Plan de contingencia pendiente |
| Proveedor | Límite de tamaño de 25 MB en Whisper | Riesgo abierto | ERR-005; planificado para V3 |

### 5.2 Medición de KPI

**Figura 22. KPI de tiempo, coste y error (sintéticos, 30 audios).**

| KPI | Línea base (manual) | V1 | V2 | Variación frente a manual |
|---|---|---|---|---|
| Tiempo de procesamiento por audio de 60 min | 50 min | 6,1 min | 7,8 min | −84 % |
| Coste de API por audio de 60 min | 0 USD | 0,36 USD | 0,36 USD | Nuevo gasto |
| Coste total del conjunto (1.640 min) | No aplica | 9,84 USD | 9,91 USD | No aplica |
| Ejecuciones con todas las citas válidas | No medido | 25 de 30 (83 %) | 30 de 30 guardadas (100 %) | +17 puntos |
| Ideas rechazadas por falso negativo | No aplica | 0 | 4 de 147 ideas (2,7 %) | Costo de la validación estricta |
| Resúmenes publicados sin aprobación | No aplica | Sin control | 0 | Control total |

La versión V2 es más lenta que V1 porque añade el paso de validación y el tiempo de espera de los reintentos, pero el aumento de 1,7 minutos es pequeño frente a la diferencia con el proceso manual. El coste de V2 es prácticamente igual al de V1, porque la validación en código no genera llamadas adicionales.

### 5.3 Dos aprendizajes

1. **La validación determinista es más barata que la revisión del modelo.** La comprobación literal en código eliminó todas las citas inventadas de V2 (Figura 18) sin añadir coste de API. El precio fue un 2,7 % de falsos negativos (Figura 22), que se aceptó porque una cita rechazada se revisa, pero una cita falsa guardada no se detecta sin auditoría.
2. **Un fallo sin registro es peor que un fallo con reintento.** En V1, el error 503 detuvo el flujo sin dejar rastro, y el equipo lo detectó un día después (Figura 19). En V2, los reintentos y el registro en Sheets convierten el fallo en un evento visible y, en la mayoría de los casos, recuperable sin intervención.

### 5.4 Análisis crítico

**Por qué este enfoque.** Medir tiempo, coste y error con la misma batería de pruebas permite comparar V1 y V2 de forma justa y plausible, en el afán de una mejor comparativa.

**¿El KPI mide el valor real o solo la velocidad?** El KPI, como cualquier indicador de desempeño otorga una medida general clave de la métrica, por lo que el valor está capturado en términos globales. Es nuestro criterio determinar que dado que el objetivo es abreviar el tiempo, el valor está en función del KPI.

**¿Qué riesgo queda abierto y por qué decidiste aceptarlo?** Evidentemente, la calidad y veracidad del procedimiento de extracción está dado por hecho, mas el riesgo consiste en aceptar esta premisa. Se acepta debido a la calidad de extracción subjetivamente demostrada en el ámbito general.