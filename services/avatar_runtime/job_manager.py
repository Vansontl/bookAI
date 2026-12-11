"""GPU Resource Scheduler — prioritizes live Avatar QA over background Blender HQ renders."""
from __future__ import annotations

import threading
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from services.api.app.models import GpuJobQueue

PRIORITY_MAP = {
    "avatar_live": 1,
    "avatar_short": 2,
    "blender_preview": 3,
    "blender_hq": 4,
}

_GPU_LOCK = threading.Lock()
_ACTIVE_JOB: dict[str, Any] | None = None
_WAITING_HIGH_PRIORITY = 0
_COUNTER_LOCK = threading.Lock()


def enqueue_gpu_job(
    db: Session | None,
    *,
    job_type: str,
    target_id: str | None = None,
    estimated_vram_mb: int = 3400,
) -> str:
    job_id = str(uuid.uuid4())
    priority = PRIORITY_MAP.get(job_type, 4)
    if db is not None:
        db.add(
            GpuJobQueue(
                id=job_id,
                job_type=job_type,
                priority=priority,
                status="queued",
                payload_ref=target_id,
                estimated_vram_mb=estimated_vram_mb,
            )
        )
        db.commit()
    return job_id


def update_gpu_job(
    db: Session | None,
    job_id: str,
    *,
    status: str,
) -> None:
    if db is None:
        return
    row = db.query(GpuJobQueue).filter(GpuJobQueue.id == job_id).first()
    if not row:
        return
    row.status = status
    if status == "running" and not row.started_at:
        row.started_at = datetime.now(timezone.utc)
    if status in ("completed", "failed", "cancelled"):
        row.finished_at = datetime.now(timezone.utc)
    db.commit()


@contextmanager
def acquire_gpu_slot(
    db: Session | None,
    *,
    job_type: str,
    target_id: str | None = None,
    timeout_sec: float = 180.0,
):
    """Acquire exclusive GPU compute slot obeying priority starvation protection."""
    global _ACTIVE_JOB, _WAITING_HIGH_PRIORITY
    is_avatar = job_type in ("avatar_live", "avatar_short")
    job_id = enqueue_gpu_job(db, job_type=job_type, target_id=target_id)
    if is_avatar:
        with _COUNTER_LOCK:
            _WAITING_HIGH_PRIORITY += 1
    else:
        deadline = time.monotonic() + min(30.0, timeout_sec)
        while time.monotonic() < deadline:
            with _COUNTER_LOCK:
                if _WAITING_HIGH_PRIORITY == 0:
                    break
            time.sleep(0.2)

    acquired = _GPU_LOCK.acquire(timeout=timeout_sec)
    if is_avatar:
        with _COUNTER_LOCK:
            _WAITING_HIGH_PRIORITY = max(0, _WAITING_HIGH_PRIORITY - 1)

    if not acquired:
        update_gpu_job(db, job_id, status="failed")
        raise TimeoutError(f"GPU bận xử lý tác vụ khác ({_ACTIVE_JOB})")

    _ACTIVE_JOB = {"job_id": job_id, "job_type": job_type, "target_id": target_id, "started_at": time.time()}
    update_gpu_job(db, job_id, status="running")
    try:
        yield job_id
        update_gpu_job(db, job_id, status="completed")
    except Exception:
        update_gpu_job(db, job_id, status="failed")
        raise
    finally:
        _ACTIVE_JOB = None
        _GPU_LOCK.release()


def get_scheduler_snapshot(db: Session | None = None) -> dict[str, Any]:
    recent: list[dict[str, Any]] = []
    if db is not None:
        rows = db.query(GpuJobQueue).order_by(GpuJobQueue.created_at.desc()).limit(20).all()
        recent = [
            {
                "id": r.id,
                "job_type": r.job_type,
                "priority": r.priority,
                "status": r.status,
                "payload_ref": r.payload_ref,
                "estimated_vram_mb": r.estimated_vram_mb,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ]
    return {
        "active_job": _ACTIVE_JOB,
        "waiting_high_priority": _WAITING_HIGH_PRIORITY,
        "recent_jobs": recent,
    }
