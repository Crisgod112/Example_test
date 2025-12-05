from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import uvicorn
import json
from datetime import datetime
import asyncio
from dotenv import load_dotenv
import os

from models import *
from services import *

load_dotenv()

app = FastAPI(title="Sentiment Analysis API Test")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_KEY = os.getenv("API_KEY", "test_api_key_12345")

def verify_api_key(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
    
    token = authorization.replace("Bearer ", "")
    if token != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return token

@app.get("/")
async def root():
    return {
        "message": "Sentiment Analysis API Test",
        "version": "1.0.0",
        "endpoints": {
            "sessions": "/sessions/",
            "websocket": "/ws/{session_id}/{activity_uuid}"
        }
    }

@app.get("/users/{user_id}/config")
async def get_config(user_id: int, api_key: str = Depends(verify_api_key)):
    return get_user_config(user_id)

@app.patch("/users/{user_id}/config")
async def update_config(
    user_id: int, 
    request: UpdateUserConfigRequest,
    api_key: str = Depends(verify_api_key)
):
    return update_user_config(user_id, request.settings)

@app.post("/sessions/")
async def create_session_endpoint(
    request: CreateSessionRequest,
    api_key: str = Depends(verify_api_key)
):
    return create_session(
        request.user_id,
        request.disability_type,
        request.cognitive_analysis_enabled
    )

@app.post("/sessions/{session_id}/pause")
async def pause_session(session_id: str, api_key: str = Depends(verify_api_key)):
    print(f"\n[SESSION PAUSED] {session_id}\n")
    return {"status": "paused"}

@app.post("/sessions/{session_id}/resume")
async def resume_session(session_id: str, api_key: str = Depends(verify_api_key)):
    print(f"\n[SESSION RESUMED] {session_id}\n")
    return {"status": "resumed"}

@app.delete("/sessions/{session_id}")
async def finalize_session(session_id: str, api_key: str = Depends(verify_api_key)):
    if session_id in sessions:
        del sessions[session_id]
    print(f"\n[SESSION FINALIZED] {session_id}\n")
    return {"status": "finalized"}

@app.post("/sessions/{session_id}/activity/start")
async def start_activity_endpoint(
    session_id: str,
    request: StartActivityRequest,
    api_key: str = Depends(verify_api_key)
):
    return start_activity(
        session_id,
        request.external_activity_id,
        request.title,
        request.activity_type
    )

@app.post("/activities/{activity_uuid}/complete")
async def complete_activity_endpoint(
    activity_uuid: str,
    request: CompleteActivityRequest,
    api_key: str = Depends(verify_api_key)
):
    return complete_activity(activity_uuid, request.feedback)

@app.post("/activities/{activity_uuid}/abandon")
async def abandon_activity_endpoint(
    activity_uuid: str,
    api_key: str = Depends(verify_api_key)
):
    return abandon_activity(activity_uuid)

@app.post("/activities/{activity_uuid}/pause")
async def pause_activity_endpoint(
    activity_uuid: str,
    api_key: str = Depends(verify_api_key)
):
    return pause_activity(activity_uuid)

@app.post("/activities/{activity_uuid}/resume")
async def resume_activity_endpoint(
    activity_uuid: str,
    api_key: str = Depends(verify_api_key)
):
    return resume_activity(activity_uuid)

@app.websocket("/ws/{session_id}/{activity_uuid}")
async def websocket_endpoint(websocket: WebSocket, session_id: str, activity_uuid: str, api_key: str):
    if api_key != API_KEY:
        await websocket.close(code=1008)
        return
    
    await websocket.accept()
    connection_key = f"{session_id}_{activity_uuid}"
    active_connections[connection_key] = websocket
    
    print(f"\n{'='*60}")
    print(f"[WEBSOCKET CONNECTED]")
    print(f"{'='*60}")
    print(f"Session: {session_id}")
    print(f"Activity: {activity_uuid}")
    print(f"Connection Key: {connection_key}")
    print(f"{'='*60}\n")
    
    notification_task = None
    
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            msg_type = message.get("type")
            
            if msg_type == "handshake":
                print(f"\n{'='*60}")
                print(f"[HANDSHAKE RECEIVED]")
                print(f"{'='*60}")
                print(f"User ID: {message.get('user_id')}")
                print(f"External Activity ID: {message.get('external_activity_id')}")
                print(f"{'='*60}\n")
                
                await websocket.send_json({"type": "handshake_ack"})
                
                if notification_task is None:
                    notification_task = asyncio.create_task(
                        send_periodic_notifications(websocket, activity_uuid)
                    )
                
            elif msg_type == "ping":
                await websocket.send_json({"type": "pong"})
                
            else:
                print(f"\n{'='*60}")
                print(f"[FRAME RECEIVED]")
                print(f"{'='*60}")
                
                metadata = message.get("metadata", {})
                print(f"Timestamp: {metadata.get('timestamp')}")
                print(f"User ID: {metadata.get('user_id')}")
                print(f"Session ID: {metadata.get('session_id')}")
                print(f"External Activity ID: {metadata.get('external_activity_id')}")
                
                print(f"\n--- ANALISIS DE SENTIMIENTO ---")
                analisis = message.get("analisis_sentimiento", {})
                emocion = analisis.get("emocion_principal", {})
                print(f"Emocion: {emocion.get('nombre')}")
                print(f"Confianza: {emocion.get('confianza'):.2f}")
                print(f"Estado Cognitivo: {emocion.get('estado_cognitivo')}")
                
                desglose = analisis.get("desglose_emociones", [])
                if desglose:
                    print(f"\nDesglose de Emociones:")
                    for emo in desglose[:3]:
                        print(f"  - {emo.get('emocion')}: {emo.get('confianza'):.1f}%")
                
                print(f"\n--- DATOS BIOMETRICOS ---")
                biometricos = message.get("datos_biometricos", {})
                
                atencion = biometricos.get("atencion", {})
                print(f"Mirando Pantalla: {atencion.get('mirando_pantalla')}")
                orientacion = atencion.get("orientacion_cabeza", {})
                print(f"Orientacion Cabeza - Pitch: {orientacion.get('pitch'):.2f}, Yaw: {orientacion.get('yaw'):.2f}")
                
                somnolencia = biometricos.get("somnolencia", {})
                print(f"Esta Durmiendo: {somnolencia.get('esta_durmiendo')}")
                print(f"Apertura Ojos (EAR): {somnolencia.get('apertura_ojos_ear'):.3f}")
                
                print(f"Rostro Detectado: {biometricos.get('rostro_detectado')}")
                print(f"{'='*60}\n")
                
    except WebSocketDisconnect:
        print(f"\n{'='*60}")
        print(f"[WEBSOCKET DISCONNECTED]")
        print(f"{'='*60}")
        print(f"Connection Key: {connection_key}")
        print(f"{'='*60}\n")
    except Exception as e:
        print(f"\n{'='*60}")
        print(f"[WEBSOCKET ERROR]")
        print(f"{'='*60}")
        print(f"Connection Key: {connection_key}")
        print(f"Error: {e}")
        print(f"{'='*60}\n")
    finally:
        if notification_task:
            notification_task.cancel()
        if connection_key in active_connections:
            del active_connections[connection_key]

            
if __name__ == "__main__":
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 8000))
    
    print("\n" + "="*60)
    print("  SENTIMENT ANALYSIS API TEST SERVER")
    print("="*60)
    print(f"\n  URL: http://{HOST}:{PORT}")
    print(f"  API Key: {API_KEY}")
    print(f"  WebSocket: ws://{HOST}:{PORT}/ws/{{session_id}}/{{activity_uuid}}?api_key={API_KEY}")
    print("\n" + "="*60 + "\n")
    
    uvicorn.run(app, host=HOST, port=PORT)