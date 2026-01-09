"""
Save slot metadata structure.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class SaveSlot:
    """
    Metadata for a save slot.
    """
    slot_id: str
    filename: str
    timestamp: str
    is_finished: bool
    preview: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        """Serializes the slot to a dictionary."""
        return {
            "id": self.slot_id,
            "filename": self.filename,
            "timestamp": self.timestamp,
            "is_finished": self.is_finished,
            "preview": dict(self.preview),
        }

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "SaveSlot":
        """Creates a SaveSlot from a dictionary."""
        return SaveSlot(
            slot_id=d["id"],
            filename=d["filename"],
            timestamp=d["timestamp"],
            is_finished=bool(d.get("is_finished", False)),
            preview=dict(d.get("preview", {})),
        )
