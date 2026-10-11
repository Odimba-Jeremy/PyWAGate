from pydantic import BaseModel, Field
from typing import Optional, List, Any

class StandardResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None

class StartSessionRequest(BaseModel):
    session_id: str = Field(..., description="Unique identifier for the session, e.g. 'default'")
    name: Optional[str] = Field("WhatsApp Account", description="Friendly name for the session")

class SessionResponse(BaseModel):
    id: str
    name: str
    status: str
    phone_number: Optional[str] = None
    qr_code: Optional[str] = None
    created_at: str
    updated_at: str

class QRCodeResponse(BaseModel):
    session_id: str
    qr_code: Optional[str]
    qr_image: Optional[str] = None
    status: str

class SendTextMessageRequest(BaseModel):
    session_id: str = Field("default", description="Session identifier")
    to: str = Field(..., description="Recipient phone number with country code, e.g. '33612345678'")
    message: str = Field(..., description="Text message content to send")

class SendMediaMessageRequest(BaseModel):
    session_id: str = Field("default", description="Session identifier")
    to: str = Field(..., description="Recipient phone number with country code")
    caption: Optional[str] = Field("", description="Optional caption for the media")
    media_url: str = Field(..., description="Public URL of the media file or data URI")

class MessageItem(BaseModel):
    id: str
    session_id: str
    to_number: Optional[str]
    from_number: Optional[str]
    content: Optional[str]
    media_url: Optional[str]
    direction: str
    status: str
    created_at: str

class WebhookCreateRequest(BaseModel):
    url: str = Field(..., description="Webhook destination URL (POST)")
    events: Optional[str] = Field("*", description="Comma-separated events or '*' for all")
    secret: Optional[str] = Field(None, description="Secret key used for HMAC SHA256 signature verification")

class WebhookResponse(BaseModel):
    id: int
    url: str
    events: str
    secret: Optional[str]
    active: int
    created_at: str

class ApiKeyCreateRequest(BaseModel):
    name: str = Field(..., description="Nom identifiant de l'application (ex: 'App Mobile', 'CRM')")

class ApiKeyItem(BaseModel):
    id: int
    name: str
    key: str
    active: int
    created_at: str

class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, description="Nom d'utilisateur")
    password: str = Field(..., min_length=4, description="Mot de passe")
    email: Optional[str] = Field(None, description="Adresse email optionnelle")

class LoginRequest(BaseModel):
    username: str = Field(..., description="Nom d'utilisateur ou Email ou Clé API")
    password: Optional[str] = Field("", description="Mot de passe")

class RecoveryRequest(BaseModel):
    identifier: str = Field(..., description="Nom d'utilisateur ou Email")
    recovery_key: str = Field(..., description="Clé de récupération reçue à l'inscription (REC-XXXX-...)")
    new_password: str = Field(..., min_length=4, description="Nouveau mot de passe")

class ToggleRegistrationRequest(BaseModel):
    allow: bool = Field(..., description="True pour autoriser les inscriptions, False pour les fermer")

