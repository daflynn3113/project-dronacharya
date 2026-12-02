import base64
from email.message import EmailMessage
import os
from typing import Any, Dict, List, Optional
import httpx


class EcosystemHub:
    def __init__(
        self,
        whatsapp_phone_number_id: Optional[str] = None,
        whatsapp_token: Optional[str] = None,
        youtube_api_key: Optional[str] = None,
        gmail_sender: str = "noreply@dronacharya.edu.in",
    ) -> None:
        self.whatsapp_phone_number_id = whatsapp_phone_number_id or os.getenv(
            "WHATSAPP_PHONE_NUMBER_ID", ""
        )
        self.whatsapp_token = whatsapp_token or os.getenv(
            "WHATSAPP_ACCESS_TOKEN", ""
        )
        self.youtube_api_key = youtube_api_key or os.getenv("YOUTUBE_API_KEY", "")
        self.gmail_sender = gmail_sender

    async def send_whatsapp_template(
        self,
        recipient_e164: str,
        template_name: str,
        language_code: str,
        body_params: List[str],
    ) -> Dict[str, Any]:
        if not self.whatsapp_phone_number_id or not self.whatsapp_token:
            return {
                "channel": "whatsapp",
                "mode": "dry_run",
                "to": recipient_e164,
                "template": template_name,
                "params": body_params,
            }
        url = (
            f"https://graph.facebook.com/v21.0/"
            f"{self.whatsapp_phone_number_id}/messages"
        )
        payload = {
            "messaging_product": "whatsapp",
            "to": recipient_e164,
            "type": "template",
            "template": {
                "name": template_name,
                "language": {"code": language_code},
                "components": [
                    {
                        "type": "body",
                        "parameters": [{"type": "text", "text": p} for p in body_params],
                    }
                ],
            },
        }
        headers = {
            "Authorization": f"Bearer {self.whatsapp_token}",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            return resp.json()

    def build_gmail_raw_message(
        self, to_email: str, subject: str, html_body: str
    ) -> str:
        msg = EmailMessage()
        msg["From"] = self.gmail_sender
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.set_content(
            "View this Dronacharya academic update in an HTML-capable client."
        )
        msg.add_alternative(html_body, subtype="html")
        return base64.urlsafe_b64encode(msg.as_bytes()).decode("utf-8")

    async def send_gmail_message(
        self, gmail_service: Any, to_email: str, subject: str, html_body: str
    ) -> Dict[str, Any]:
        raw_payload = {
            "raw": self.build_gmail_raw_message(to_email, subject, html_body)
        }
        sent = (
            gmail_service.users()
            .messages()
            .send(userId="me", body=raw_payload)
            .execute()
        )
        return {"channel": "gmail", "message_id": sent.get("id"), "to": to_email}

    async def fetch_curated_playlist_items(
        self, playlist_id: str, max_results: int = 10
    ) -> List[Dict[str, str]]:
        if not self.youtube_api_key:
            return [
                {
                    "video_id": "SAMPLE_VEDA_01",
                    "title": "Rig Veda & Devanagari Swara Phonetics - Module 1",
                    "offline_cache_eligible": "true",
                }
            ]
        url = "https://www.googleapis.com/youtube/v3/playlistItems"
        params = {
            "part": "snippet,contentDetails",
            "playlistId": playlist_id,
            "maxResults": max_results,
            "key": self.youtube_api_key,
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
        return [
            {
                "video_id": item.get("snippet", {})
                .get("resourceId", {})
                .get("videoId", ""),
                "title": item.get("snippet", {}).get("title", "Untitled Lecture"),
                "published_at": item.get("snippet", {}).get("publishedAt", ""),
                "offline_cache_eligible": "true",
            }
            for item in data.get("items", [])
        ]
