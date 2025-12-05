from datetime import datetime
from typing import Dict, List
import asyncio

sessions: Dict[str, Dict] = {}
activities: Dict[str, Dict] = {}
active_connections: Dict[str, object] = {}

def create_session(user_id: int, disability_type: str, cognitive_enabled: bool) -> Dict:
    session_id = f"sess_{datetime.now().timestamp()}"
    sessions[session_id] = {
        "session_id": session_id,
        "user_id": user_id,
        "disability_type": disability_type,
        "cognitive_analysis_enabled": cognitive_enabled,
        "status": "active",
        "created_at": datetime.now().isoformat()
    }
    print(f"\n{'='*60}")
    print(f"[SESSION CREATED] {session_id}")
    print(f"{'='*60}")
    print(f"User ID: {user_id}")
    print(f"Disability Type: {disability_type}")
    print(f"Cognitive Analysis: {cognitive_enabled}")
    print(f"{'='*60}\n")
    return {"session_id": session_id, "status": "active"}

def start_activity(session_id: str, external_id: int, title: str, activity_type: str) -> Dict:
    activity_uuid = f"act_{datetime.now().timestamp()}"
    activities[activity_uuid] = {
        "activity_uuid": activity_uuid,
        "session_id": session_id,
        "external_activity_id": external_id,
        "title": title,
        "activity_type": activity_type,
        "status": "in_progress",
        "started_at": datetime.now().isoformat()
    }
    print(f"\n{'='*60}")
    print(f"[ACTIVITY STARTED] {activity_uuid}")
    print(f"{'='*60}")
    print(f"Session: {session_id}")
    print(f"Title: {title}")
    print(f"Type: {activity_type}")
    print(f"{'='*60}\n")
    return {"activity_uuid": activity_uuid, "status": "in_progress"}

def complete_activity(activity_uuid: str, feedback: Dict) -> Dict:
    if activity_uuid in activities:
        activities[activity_uuid]["status"] = "completada"
        activities[activity_uuid]["completed_at"] = datetime.now().isoformat()
        print(f"\n{'='*60}")
        print(f"[ACTIVITY COMPLETED] {activity_uuid}")
        print(f"{'='*60}")
        print(f"Feedback: {feedback}")
        print(f"{'='*60}\n")
        return {"status": "completada"}
    return {"status": "not_found"}

def abandon_activity(activity_uuid: str) -> Dict:
    if activity_uuid in activities:
        activities[activity_uuid]["status"] = "abandonada"
        print(f"\n{'='*60}")
        print(f"[ACTIVITY ABANDONED] {activity_uuid}")
        print(f"{'='*60}\n")
        return {"status": "abandonada"}
    return {"status": "not_found"}

def pause_activity(activity_uuid: str) -> Dict:
    if activity_uuid in activities:
        activities[activity_uuid]["status"] = "paused"
        print(f"\n{'='*60}")
        print(f"[ACTIVITY PAUSED] {activity_uuid}")
        print(f"{'='*60}\n")
        return {"status": "paused"}
    return {"status": "not_found"}

def resume_activity(activity_uuid: str) -> Dict:
    if activity_uuid in activities:
        activities[activity_uuid]["status"] = "in_progress"
        print(f"\n{'='*60}")
        print(f"[ACTIVITY RESUMED] {activity_uuid}")
        print(f"{'='*60}\n")
        return {"status": "in_progress"}
    return {"status": "not_found"}

user_configs: Dict[int, Dict] = {}

def get_user_config(user_id: int) -> Dict:
    if user_id not in user_configs:
        user_configs[user_id] = {
            "user_id": user_id,
            "updated_at": datetime.now().isoformat(),
            "settings": {
                "cognitive_analysis_enabled": True,
                "text_notifications": True,
                "video_suggestions": True,
                "vibration_alerts": True,
                "pause_suggestions": False
            }
        }
    print(f"\n[USER CONFIG GET] User {user_id}\n")
    return user_configs[user_id]

def update_user_config(user_id: int, settings: Dict) -> Dict:
    if user_id not in user_configs:
        user_configs[user_id] = get_user_config(user_id)
    
    user_configs[user_id]["settings"].update(settings)
    user_configs[user_id]["updated_at"] = datetime.now().isoformat()
    
    print(f"\n[USER CONFIG UPDATED] User {user_id}")
    print(f"Settings: {settings}\n")
    return user_configs[user_id]

async def send_periodic_notifications(websocket, activity_uuid: str):
    counter = 0
    video_url = "https://res.cloudinary.com/doeofn1nd/video/upload/v1752085607/samples/elephants.mp4"
    
    while activity_uuid in activities and activities[activity_uuid]["status"] == "in_progress":
        await asyncio.sleep(60)
        
        if activity_uuid not in activities or activities[activity_uuid]["status"] != "in_progress":
            break
            
        counter += 1
        
        if counter % 2 == 1:
            notification = {
                "packet_id": f"evt_text_{counter}",
                "timestamp": datetime.now().isoformat(),
                "type": "intervention",
                "triggers": {
                    "video_url": None,
                    "display_text": f"Notificacion {counter}: Mantén la concentración en tu actividad",
                    "vibration_enabled": True
                },
                "details": {
                    "metric_name": "attention_check",
                    "value": 0.75,
                    "confidence": 0.85,
                    "duration_ms": 5000
                }
            }
            print(f"\n{'='*60}")
            print(f"[NOTIFICATION SENT - TEXT]")
            print(f"{'='*60}")
            print(f"Packet ID: {notification['packet_id']}")
            print(f"Message: {notification['triggers']['display_text']}")
            print(f"{'='*60}\n")
        else:
            notification = {
                "packet_id": f"evt_video_{counter}",
                "timestamp": datetime.now().isoformat(),
                "type": "intervention",
                "triggers": {
                    "video_url": video_url,
                    "display_text": f"Video recomendado {counter}: Tutorial de apoyo",
                    "vibration_enabled": True
                },
                "details": {
                    "metric_name": "learning_support",
                    "value": 0.82,
                    "confidence": 0.90,
                    "duration_ms": 5000
                }
            }
            print(f"\n{'='*60}")
            print(f"[NOTIFICATION SENT - VIDEO]")
            print(f"{'='*60}")
            print(f"Packet ID: {notification['packet_id']}")
            print(f"URL: {video_url}")
            print(f"Message: {notification['triggers']['display_text']}")
            print(f"{'='*60}\n")
        
        try:
            await websocket.send_json(notification)
        except:
            break