# persistence/save_slot.py

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class SaveSlot:
    """
    Metadata + filename pointer. Conținutul complet e în fișierul save_XXX.json.
    """
    slot_id: str                 # ex: "save_004"
    filename: str                # ex: "save_004.json"
    timestamp: str               # ISO string
    is_finished: bool
    preview: Dict[str, Any]      # ex: board_size, moves, black_score, white_score

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.slot_id,
            "filename": self.filename,
            "timestamp": self.timestamp,
            "is_finished": self.is_finished,
            "preview": dict(self.preview),
        }

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "SaveSlot":
        return SaveSlot(
            slot_id=d["id"],
            filename=d["filename"],
            timestamp=d["timestamp"],
            is_finished=bool(d.get("is_finished", False)),
            preview=dict(d.get("preview", {})),
        )
