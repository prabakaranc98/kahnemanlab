"""
SSE event bus — per-run asyncio queues for live frontend feeds.
"""
from __future__ import annotations

import asyncio
from typing import Dict, Optional

# Maps run_id → asyncio.Queue of serialized event dicts
_queues: Dict[str, asyncio.Queue] = {}


def get_queue(run_id: str) -> asyncio.Queue:
    if run_id not in _queues:
        _queues[run_id] = asyncio.Queue(maxsize=1000)
    return _queues[run_id]


async def publish(run_id: str, event: dict) -> None:
    q = get_queue(run_id)
    try:
        q.put_nowait(event)
    except asyncio.QueueFull:
        pass  # drop oldest if full


async def publish_sentinel(run_id: str) -> None:
    q = get_queue(run_id)
    await q.put(None)


def cleanup(run_id: str) -> None:
    _queues.pop(run_id, None)
