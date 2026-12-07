from typing import Dict

from ..engines.gm_loop import GMLoop
from ..persistence.db import create_campaign_engine
from ..persistence.event_store import EventStore
from .campaign_service import campaign_service


class SessionManager:
    """In-process cache of per-campaign GM loops, rehydrated from the event log."""

    def __init__(self):
        self.sessions: Dict[str, dict] = {}

    def get_loop(self, session_id: str) -> GMLoop:
        return self.get_session(session_id)["gm_loop"]

    def get_session(self, session_id: str) -> dict:
        if session_id not in self.sessions:
            campaign = campaign_service.get(session_id)
            if campaign is None:
                raise KeyError(f"Session {session_id} not found")
            loop = GMLoop(campaign.mode.value)
            loop.orchestrator.state["campaign"] = {
                "title": campaign.title, "setting": campaign.setting_pack_id,
                "document_ids": campaign.source_document_ids,
                "campaign_genres": (campaign.bible or {}).get("legacy_campaign_genres", []),
            }
            engine = create_campaign_engine()
            try:
                events = EventStore(engine).read(session_id)
            finally:
                engine.dispose()
            characters = []
            for event in events:
                if event.type == "character.created":
                    characters.append(event.payload["character"])
                elif event.type == "game_state.updated":
                    loop.orchestrator.apply_state_update(event.payload["patch"])
            loop.orchestrator.state["characters"] = characters
            self.sessions[session_id] = {
                "mode": campaign.mode.value, "title": campaign.title,
                "setting": campaign.setting_pack_id,
                "document_ids": campaign.source_document_ids,
                "campaign_genres": (campaign.bible or {}).get("legacy_campaign_genres", []),
                "characters": characters, "gm_loop": loop,
            }
        return self.sessions[session_id]


session_manager = SessionManager()
