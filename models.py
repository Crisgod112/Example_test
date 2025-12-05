from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime

class CreateSessionRequest(BaseModel):
    user_id: int
    disability_type: str
    cognitive_analysis_enabled: bool

class StartActivityRequest(BaseModel):
    external_activity_id: int
    title: str
    activity_type: str
    subtitle: Optional[str] = None
    content: Optional[str] = None

class CompleteActivityRequest(BaseModel):
    feedback: Dict[str, Any]

class UpdateUserConfigRequest(BaseModel):
    settings: Dict[str, bool]

class HandshakeMessage(BaseModel):
    type: str
    user_id: int
    external_activity_id: int

class PingMessage(BaseModel):
    type: str
    timestamp: int

class FrameData(BaseModel):
    face_metrics: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None