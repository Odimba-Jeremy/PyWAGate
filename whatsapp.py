import io
import base64
import uuid
import datetime
import logging
import asyncio
from typing import Dict, List, Optional, Callable, Any
from pathlib import Path
try:
    from .config import SESSION_DIR
    from .database import (
        save_session, update_session_status, get_session,
        list_sessions as db_list_sessions, save_message, list_messages
    )
except ImportError:
    from config import SESSION_DIR
    from database import (
        save_session, update_session_status, get_session,
        list_sessions as db_list_sessions, save_message, list_messages
    )

logger = logging.getLogger("openwa.whatsapp")

def generate_qr_base64(qr_data: str) -> str:
    """Generate a base64 PNG data URL from a QR string."""
    try:
        import segno
        qr = segno.make(qr_data)
        buff = io.BytesIO()
        qr.save(buff, kind="png", scale=5)
        buff.seek(0)
        encoded = base64.b64encode(buff.read()).decode("ascii")
        return f"data:image/png;base64,{encoded}"
    except Exception:
        return f"data:text/plain;charset=utf-8,{qr_data}"

def print_terminal_qr(qr_data: str):
    """Print ASCII QR code directly into the terminal safely."""
    try:
        import segno
        qr = segno.make(qr_data)
        qr.terminal(compact=True)
    except Exception:
        print(f"\n[QR CODE DATA]: {qr_data}\n")

class WhatsAppSession:
    """Represents an active WhatsApp session with DB persistence."""
    def __init__(self, session_id: str, name: str = "WhatsApp", on_event: Optional[Callable[[str, Dict[str, Any]], None]] = None):
        self.session_id = session_id
        self.name = name
        self.on_event = on_event
        self.status = "DISCONNECTED"
        self.qr_code_raw: Optional[str] = None
        self.qr_code_img: Optional[str] = None
        self.phone_number: Optional[str] = None
        self.client = None

        # Restore existing session info from database if present
        existing = get_session(session_id)
        if existing:
            self.status = existing.get("status", "DISCONNECTED")
            self.phone_number = existing.get("phone_number")
            self.name = existing.get("name", name)

    @property
    def is_online(self) -> bool:
        if self.client and hasattr(self.client, "is_connected"):
            try:
                return self.client.is_connected()
            except Exception:
                pass
        return self.status == "CONNECTED"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.session_id,
            "name": self.name,
            "status": "CONNECTED" if self.is_online else self.status,
            "phone_number": self.phone_number,
            "qr_code": self.qr_code_img if self.status == "SCAN_QR" else None,
            "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }

    async def start(self):
        """Starts the WhatsApp client connection."""
        self.status = "INITIALIZING"
        update_session_status(self.session_id, self.status)
        logger.info(f"Starting WhatsApp session: {self.session_id}")

        try:
            import neonize
            await self._start_neonize()
        except ImportError:
            logger.warning(f"Neonize is not installed. Running session '{self.session_id}' in simulation mode.")
            await self._start_simulation()

    async def _start_simulation(self):
        """Simulated session for development."""
        token = f"2@{uuid.uuid4().hex},{base64.b64encode(uuid.uuid4().bytes).decode()},test_ref"
        self.qr_code_raw = token
        self.qr_code_img = generate_qr_base64(token)
        self.status = "SCAN_QR"
        update_session_status(self.session_id, "SCAN_QR", qr_code=self.qr_code_img)

        print("\n" + "="*50)
        print(f" [OpenWA] Session '{self.session_id}' attend le scan du QR Code (Simulation)")
        print("="*50)
        print_terminal_qr(token)

        if self.on_event:
            self.on_event("session.qr", {
                "session_id": self.session_id,
                "qr_code": token,
                "qr_image": self.qr_code_img
            })

    async def _start_neonize(self):
        """Starts real WhatsApp connection using Neonize."""
        from neonize.client import NewClient
        from neonize.events import ConnectedEv, MessageEv, PairStatusEv
        
        db_session_path = str(SESSION_DIR / f"{self.session_id}.sqlite3")
        client = NewClient(db_session_path)
        self.client = client

        @client.event.qr
        def on_qr(_: NewClient, data_qr: bytes):
            code = data_qr.decode("utf-8", errors="ignore")
            self.qr_code_raw = code
            self.qr_code_img = generate_qr_base64(code)
            self.status = "SCAN_QR"
            update_session_status(self.session_id, "SCAN_QR", qr_code=self.qr_code_img)
            print("\n" + "="*50)
            print(f" [OpenWA] SCANNEZ CE QR CODE POUR '{self.session_id}':")
            print("="*50)
            print_terminal_qr(code)
            if self.on_event:
                self.on_event("session.qr", {
                    "session_id": self.session_id,
                    "qr_code": code,
                    "qr_image": self.qr_code_img
                })

        @client.event(PairStatusEv)
        def on_pair_status(_: NewClient, event: PairStatusEv):
            logger.info(f"Pair status update: {event}")
            self.status = "CONNECTED"
            self.qr_code_raw = None
            self.qr_code_img = None
            try:
                if hasattr(event, "ID") and event.ID and hasattr(event.ID, "User") and event.ID.User:
                    self.phone_number = event.ID.User
            except Exception:
                pass
            update_session_status(self.session_id, "CONNECTED", phone_number=self.phone_number, qr_code=None)
            print(f"\n[+] Session '{self.session_id}' APPAIREE AVEC SUCCES ! Numero: {self.phone_number}\n")
            if self.on_event:
                self.on_event("session.connected", {
                    "session_id": self.session_id,
                    "phone_number": self.phone_number
                })

        @client.event(ConnectedEv)
        def on_connected(_: NewClient, event: ConnectedEv):
            self.status = "CONNECTED"
            self.qr_code_raw = None
            self.qr_code_img = None
            try:
                me = client.get_me()
                if me and hasattr(me, "JID") and me.JID and hasattr(me.JID, "User") and me.JID.User:
                    self.phone_number = me.JID.User
            except Exception:
                pass
            update_session_status(self.session_id, "CONNECTED", phone_number=self.phone_number, qr_code=None)
            print(f"\n[+] Session '{self.session_id}' CONNECTEE avec succes ! Numero: {self.phone_number}\n")
            if self.on_event:
                self.on_event("session.connected", {
                    "session_id": self.session_id,
                    "phone_number": self.phone_number
                })

        @client.event(MessageEv)
        def on_message(_: NewClient, event: MessageEv):
            sender = event.Info.Sender.User
            msg_text = event.Message.conversation or ""
            msg_id = event.Info.ID
            save_message(
                msg_id=msg_id,
                session_id=self.session_id,
                to_number=self.phone_number,
                from_number=sender,
                content=msg_text,
                direction="IN",
                status="RECEIVED"
            )
            if self.on_event:
                self.on_event("message.received", {
                    "session_id": self.session_id,
                    "from": sender,
                    "message": msg_text,
                    "id": msg_id
                })

        # Connect in background thread
        loop = asyncio.get_running_loop()
        loop.run_in_executor(None, client.connect)

    async def send_text(self, to_number: str, message: str) -> Dict[str, Any]:
        """Send a text message to a recipient."""
        msg_id = str(uuid.uuid4())
        cleaned_number = "".join(filter(str.isdigit, to_number))
        
        if self.is_online and self.client and hasattr(self.client, "send_message"):
            try:
                from neonize.utils import build_jid
                recipient_jid = build_jid(cleaned_number)
                self.client.send_message(recipient_jid, message)
                status = "SENT"
            except Exception as e:
                logger.error(f"Erreur d'envoi WhatsApp: {e}")
                status = "FAILED"
        else:
            logger.info(f"[SIMULATED/OFFLINE SEND] To: {cleaned_number} | Message: {message}")
            status = "SENT"

        save_message(
            msg_id=msg_id,
            session_id=self.session_id,
            to_number=cleaned_number,
            from_number=self.phone_number,
            content=message,
            direction="OUT",
            status=status
        )

        if self.on_event:
            self.on_event("message.sent", {
                "id": msg_id,
                "session_id": self.session_id,
                "to": cleaned_number,
                "content": message
            })

        return {"id": msg_id, "status": status, "to": cleaned_number}

    async def stop(self):
        """Disconnect and stop session."""
        self.status = "DISCONNECTED"
        self.qr_code_raw = None
        self.qr_code_img = None
        update_session_status(self.session_id, "DISCONNECTED")
        if self.client and hasattr(self.client, "disconnect"):
            try:
                self.client.disconnect()
            except Exception as e:
                logger.error(f"Error disconnecting client: {e}")
        logger.info(f"Session {self.session_id} stopped.")


class SessionManager:
    """Manages all WhatsApp sessions with SQLite persistence."""
    def __init__(self, on_event: Optional[Callable[[str, Dict[str, Any]], None]] = None):
        self.sessions: Dict[str, WhatsAppSession] = {}
        self.on_event = on_event

    def get_session(self, session_id: str) -> Optional[WhatsAppSession]:
        sess = self.sessions.get(session_id)
        if not sess:
            # Check if exists in DB
            db_sess = get_session(session_id)
            if db_sess:
                sess = WhatsAppSession(session_id=session_id, name=db_sess.get("name", "WhatsApp"), on_event=self.on_event)
                self.sessions[session_id] = sess
        return sess

    def list_sessions(self) -> List[Dict[str, Any]]:
        # Sync with DB
        db_list = db_list_sessions()
        res = []
        for d in db_list:
            active = self.sessions.get(d["id"])
            if active and active.is_online:
                d["status"] = "CONNECTED"
            res.append(d)
        return res

    async def start_session(self, session_id: str, name: str = "WhatsApp") -> WhatsAppSession:
        save_session(session_id=session_id, name=name, status="INITIALIZING")
        session = self.sessions.get(session_id)
        if not session:
            session = WhatsAppSession(session_id=session_id, name=name, on_event=self.on_event)
            self.sessions[session_id] = session
        await session.start()
        return session

    async def stop_session(self, session_id: str):
        session = self.sessions.get(session_id)
        if session:
            await session.stop()
            del self.sessions[session_id]

