# persistence/save_manager.py

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .save_slot import SaveSlot


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _atomic_write_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


@dataclass
class SaveManager:
    """
    File-based save system:
      - saves/index.json keeps ordered slots list
      - saves/save_XXX.json stores full state
      - keeps max_slots newest entries, deletes oldest automatically
    """
    saves_dir: Path
    max_slots: int = 16

    @property
    def index_path(self) -> Path:
        return self.saves_dir / "index.json"

    # ----------------------------
    # Index helpers
    # ----------------------------

    def _load_index(self) -> Dict[str, Any]:
        if not self.index_path.exists():
            return {"version": 1, "slots": []}
        try:
            return json.loads(self.index_path.read_text(encoding="utf-8"))
        except Exception:
            # dacă indexul e corupt, pornim curat (mai safe decât crash)
            return {"version": 1, "slots": []}

    def _save_index(self, index: Dict[str, Any]) -> None:
        _atomic_write_json(self.index_path, index)

    def list_slots(self) -> List[SaveSlot]:
        idx = self._load_index()
        slots = []
        for raw in idx.get("slots", []):
            try:
                slots.append(SaveSlot.from_dict(raw))
            except Exception:
                continue
        return slots  # ordinea e deja newest-first (o păstrăm așa)

    # ----------------------------
    # Slot ID allocation
    # ----------------------------

    def _next_slot_number(self, existing: List[SaveSlot]) -> int:
        # găsim cel mai mare număr folosit, +1
        best = 0
        for s in existing:
            # "save_004" -> 4
            try:
                n = int(s.slot_id.split("_")[1])
                best = max(best, n)
            except Exception:
                pass
        return best + 1

    def _format_slot_id(self, n: int) -> str:
        return f"save_{n:03d}"

    # ----------------------------
    # Public API
    # ----------------------------

    def save_new(
        self,
        *,
        state: Dict[str, Any],
        preview: Dict[str, Any],
        is_finished: bool,
    ) -> SaveSlot:
        """
        Creează un save nou (newest-first). Dacă depășește max_slots, șterge automat cel mai vechi.
        """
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

        # scriem fișierul de save
        _atomic_write_json(self.saves_dir / filename, payload)

        # update index (newest-first)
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

        # enforce max
        self._prune_excess()

        return new_slot

    def load(self, slot_id: str) -> Optional[Dict[str, Any]]:
        """
        Returnează payload-ul complet din save_XXX.json sau None dacă nu există.
        """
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
        """
        Șterge slot din index + fișierul lui. Returnează True dacă a șters ceva.
        """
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

        # delete file
        try:
            (self.saves_dir / target.filename).unlink(missing_ok=True)
        except Exception:
            pass

        # update index
        idx = self._load_index()
        idx["slots"] = [s.to_dict() for s in kept]
        self._save_index(idx)
        return True

    # ----------------------------
    # Maintenance
    # ----------------------------

    def _prune_excess(self) -> None:
        """
        Dacă avem > max_slots, șterge cele mai vechi (din coadă).
        """
        slots = self.list_slots()
        if len(slots) <= self.max_slots:
            return

        # slots e newest-first; cele de șters sunt de la final
        to_delete = slots[self.max_slots:]
        for s in to_delete:
            self.delete(s.slot_id)

    def ensure_dirs(self) -> None:
        self.saves_dir.mkdir(parents=True, exist_ok=True)
        if not self.index_path.exists():
            self._save_index({"version": 1, "slots": []})
