# 1\. API REST (Control de Flujo)

**Base URL:** `https://api.tu-servidor.com/api/v1`
**Headers Globales:**

  * `Content-Type`: `application/json`
  * `Authorization`: `Bearer {api_key}`

## A. Configuración de Usuario (Bootstrap)

*Se llama al iniciar la App para saber qué permisos tiene el usuario.*

### 1\. Obtener Configuración

  * **Método:** `GET`
  * **Endpoint:** `/users/{userId}/config`
  * **Response (200 OK):**
    ```json
    {
      "user_id": 101,
      "updated_at": "2023-10-27T09:00:00Z",
      "settings": {
        "cognitive_analysis_enabled": true,
        "text_notifications": true,
        "video_suggestions": true,
        "vibration_alerts": true,
        "pause_suggestions": false
      }
    }
    ```

### 2\. Actualizar Configuración

  * **Método:** `PATCH`
  * **Endpoint:** `/users/{userId}/config`
  * **Request Body:** (Solo lo que cambia)
    ```json
    {
      "settings": {
        "vibration_alerts": false
      }
    }
    ```
  * **Response (200 OK):** (Devuelve la config completa actualizada)

-----

## B. Gestión de Sesión

### 3\. Crear Sesión

  * **Método:** `POST`
  * **Endpoint:** `/sessions/`
  * **Request Body:**
    ```json
    {
      "user_id": 101,
      "disability_type": "adhd",
      "cognitive_analysis_enabled": true
    }
    ```
  * **Response (200 OK):**
    ```json
    {
      "session_id": "sess_uuid_12345",
      "status": "active"
    }
    ```

### 4\. Controlar Sesión

  * **Pausar:** `POST /sessions/{sessionId}/pause`
  * **Reanudar:** `POST /sessions/{sessionId}/resume`
  * **Finalizar:** `DELETE /sessions/{sessionId}`

-----

## C. Gestión de Actividades

### 5\. Iniciar Actividad

  * **Método:** `POST`
  * **Endpoint:** `/sessions/{sessionId}/activity/start`
  * **Request Body:**
    ```json
    {
      "external_activity_id": 55,
      "title": "Matemáticas",
      "activity_type": "exercise"
    }
    ```
  * **Response (200 OK):**
    ```json
    {
      "activity_uuid": "act_uuid_9876",
      "status": "in_progress"
    }
    ```

### 6\. Acciones sobre Actividad

  * **Completar:** `POST /activities/{activityUuid}/complete` (`Body: {"feedback": {...}}`)
  * **Abandonar:** `POST /activities/{activityUuid}/abandon`
  * **Pausar:** `POST /activities/{activityUuid}/pause`
  * **Reanudar:** `POST /activities/{activityUuid}/resume`

-----

# 2\. WebSocket (Tiempo Real)

**URL:** `ws://gateway.url/ws/{sessionId}/{activityUuid}?api_key={api_key}`

## A. Mensajes Enviados (Cliente ➔ Servidor)

1.  **Handshake:** `{"type": "handshake", "user_id": 101, "external_activity_id": 55}`
2.  **Ping:** `{"type": "ping", "timestamp": 1698401234}`
3.  **Frame Data:**
    ```json
    {
      "face_metrics": { ... },
      "metadata": { "timestamp": "...", "session_id": "..." }
    }
    ```

## B. Mensajes Recibidos (Servidor ➔ Cliente)

1.  **Handshake ACK:** `{"type": "handshake_ack"}`
2.  **Pong:** `{"type": "pong"}`
3.  **Event Packet (Intervenciones):**

Aquí tienes los 3 casos posibles. Tu App debe estar lista para recibir cualquiera de ellos.

### CASO 1: Solo Texto + Vibración (Lo que pediste)

*El backend quiere mostrar un aviso, pero **NO** hay video disponible.*

```json
{
  "packet_id": "evt_text_only_01",
  "timestamp": "2023-10-27T10:45:00Z",
  "type": "intervention",

  "triggers": {
    "video_url": null,  // <--- AQUÍ ESTÁ EL CAMBIO: Viene nulo
    "display_text": "¡Estás yendo muy rápido! Tómate un segundo para leer bien.",
    "vibration_enabled": true
  },

  "details": {
    "metric_name": "reading_speed_too_high",
    "value": 0.95,
    "confidence": 0.88,
    "duration_ms": 5000
  }
}
```

### CASO 2: Video + Texto + Vibración (Completo)

*El backend tiene un recurso multimedia útil.*

```json
{
  "packet_id": "evt_full_02",
  "timestamp": "2023-10-27T10:50:00Z",
  "type": "intervention",

  "triggers": {
    "video_url": "https://cdn.api.com/tips/respira.mp4", // <--- Trae URL
    "display_text": "Pareces frustrado. Mira este video corto.",
    "vibration_enabled": true
  },

  "details": { ... }
}
```

### CASO 3: Solo Vibración (Corrección Silenciosa)

*El usuario no ve nada en pantalla, solo siente el toque.*

```json
{
  "packet_id": "evt_haptic_03",
  "timestamp": "2023-10-27T10:55:00Z",
  "type": "haptic_nudge",

  "triggers": {
    "video_url": null,       // Sin video
    "display_text": null,    // Sin texto (¡El usuario no ve nada!)
    "vibration_enabled": true
  },

  "details": { ... }
}
