"""
File-based save system manager.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .save_slot import SaveSlot


def _now_iso() -> str:
    """Returns the current UTC time as an ISO string."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _atomic_write_json(path: Path, data: Dict[str, Any]) -> None:
    """Writes JSON atomically to avoid corrupted files."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


@dataclass
class SaveManager:
    """
    Manages save slots stored as JSON files on disk.
    """
    saves_dir: Path
    max_slots: int = 16

    @property
    def index_path(self) -> Path:
        """Returns the path to the index file."""
        return self.saves_dir / "index.json"

    def _load_index(self) -> Dict[str, Any]:
        """Loads the save index file."""
        if not self.index_path.exists():
            return {"version": 1, "slots": []}
        try:
            return json.loads(self.index_path.read_text(encoding="utf-8"))
        except Exception:
            return {"version": 1, "slots": []}

    def _save_index(self, index: Dict[str, Any]) -> None:
        """Saves the index file."""
        _atomic_write_json(self.index_path, index)

    def list_slots(self) -> List[SaveSlot]:
        """Returns all save slots."""
        idx = self._load_index()
        slots = []
        for raw in idx.get("slots", []):
            try:
                slots.append(SaveSlot.from_dict(raw))
            except Exception:
                continue
        return slots

    def _next_slot_number(self, existing: List[SaveSlot]) -> int:
        """Returns the next available slot number."""
        best = 0
        for s in existing:
            try:
                n = int(s.slot_id.split("_")[1])
                best = max(best, n)
            except Exception:
                pass
        return best + 1

    def _format_slot_id(self, n: int) -> str:
        """Formats a slot id from a number."""
        return f"save_{n:03d}"

    def save_new(
        self,
        *,
        state: Dict[str, Any],
        preview: Dict[str, Any],
        is_finished: bool,
    ) -> SaveSlot:
        """Creates and stores a new save slot."""
        slots = self.list_slots()
        n = self._next_slot_number(slots)
        slot_id = self._format_slot_id(n)
        filename = f"{slot_id}.json"
        ts = _now_iso()

        payload = {
            "id": slot_id,
            "timestamp": ts,
            "is_finished": bool(is_finished),
            "preview": dict(preview),
            "state": dict(state),
        }

        _atomic_write_json(self.saves_dir / filename, payload)

        new_slot = SaveSlot(
            slot_id=slot_id,
            filename=filename,
            timestamp=ts,
            is_finished=bool(is_finished),
            preview=dict(preview),
        )

        idx = self._load_index()
        idx_slots = [new_slot.to_dict()] + [s.to_dict() for s in slots]
        idx["slots"] = idx_slots
        self._save_index(idx)

        self._prune_excess()

        return new_slot

    def load(self, slot_id: str) -> Optional[Dict[str, Any]]:
        """Loads and returns a save payload."""
        slots = {s.slot_id: s for s in self.list_slots()}
        slot = slots.get(slot_id)
        if not slot:
            return None

        path = self.saves_dir / slot.filename
        if not path.exists():
            return None

        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return None

    def delete(self, slot_id: str) -> bool:
        """Deletes a save slot."""
        slots = self.list_slots()
        kept: List[SaveSlot] = []
        target: Optional[SaveSlot] = None

        for s in slots:
            if s.slot_id == slot_id:
                target = s
            else:
                kept.append(s)

        if target is None:
            return False

        try:
            (self.saves_dir / target.filename).unlink(missing_ok=True)
        except Exception:
            pass

        idx = self._load_index()
        idx["slots"] = [s.to_dict() for s in kept]
        self._save_index(idx)
        return True

    def _prune_excess(self) -> None:
        """Removes old saves if the limit is exceeded."""
        slots = self.list_slots()
        if len(slots) <= self.max_slots:
            return

        to_delete = slots[self.max_slots:]
        for s in to_delete:
            self.delete(s.slot_id)

    def ensure_dirs(self) -> None:
        """Ensures the save directory and index file exist."""
        self.saves_dir.mkdir(parents=True, exist_ok=True)
        if not self.index_path.exists():
            self._save_index({"version": 1, "slots": []})
