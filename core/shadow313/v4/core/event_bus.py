from __future__ import annotations
"""
Async event bus for Shadow313 NEXUS v4.

Provides async pub/sub event routing between modules and external consumers.
"""

import asyncio
import logging
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Optional

logger = logging.getLogger("shadow313.event_bus")


@dataclass
class Event:
    """A single event on the bus."""
    topic: str
    payload: Any
    source: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    event_id: str = field(default_factory=lambda: f"evt-{time.time_ns()}")
    priority: int = 5  # 1=highest, 10=lowest


class EventBus:
    """Async event bus for inter-module communication."""

    def __init__(self) -> None:
        self._subscribers: dict[str, list[Callable]] = {}
        self._queue: asyncio.Queue = asyncio.Queue(maxsize=10_000)
        self._running = False
        self._event_count = 0
        self._error_count = 0

    def subscribe(self, topic: str):
        """Decorator to subscribe a handler to a topic."""
        def decorator(fn: Callable) -> Callable:
            self.subscribe_fn(topic, fn)
            return fn
        return decorator

    def subscribe_fn(self, topic: str, fn: Callable) -> None:
        """Subscribe a handler function to a topic."""
        self._subscribers.setdefault(topic, []).append(fn)

    async def publish(self, event: Event) -> None:
        """Queue an event for asynchronous dispatch."""
        await self._queue.put(event)
        self._event_count += 1

    def publish_sync(self, event: Event) -> None:
        """Queue an event without waiting; drop it if the queue is full."""
        try:
            self._queue.put_nowait(event)
            self._event_count += 1
        except asyncio.QueueFull:
            logger.warning("Event bus queue full — dropping event: %s", event.topic)

    async def _dispatch(self, event: Event) -> None:
        """Dispatch an event to topic-specific and wildcard subscribers."""
        handlers = (
            list(self._subscribers.get(event.topic, ()))
            + list(self._subscribers.get("*", ()))
        )
        for handler in handlers:
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(event)
                else:
                    result = handler(event)
                    if asyncio.iscoroutine(result):
                        await result
            except Exception:
                self._error_count += 1
                logger.exception(
                    "Handler %s failed for topic %s",
                    getattr(handler, "__name__", repr(handler)),
                    event.topic,
                )

    async def run(self) -> None:
        """Run the event bus dispatch loop until stop() is called."""
        self._running = True
        logger.info("Event bus started")
        while self._running:
            try:
                event = await asyncio.wait_for(self._queue.get(), timeout=1.0)
            except asyncio.TimeoutError:
                continue
            try:
                await self._dispatch(event)
            finally:
                self._queue.task_done()
        logger.info("Event bus stopped")

    def stop(self) -> None:
        """Request that the dispatch loop stop."""
        self._running = False

    def status(self) -> dict:
        """Return bus status metrics."""
        return {
            "running": self._running,
            "queue_size": self._queue.qsize(),
            "events_total": self._event_count,
            "errors_total": self._error_count,
            "topics": list(self._subscribers.keys()),
            "subscribers": {topic: len(handlers) for topic, handlers in self._subscribers.items()},
        }


class Topics:
    """Standard event topic constants."""
    THREAT_DETECTED = "threat.detected"
    THREAT_RESOLVED = "threat.resolved"
    PROCESS_KILLED = "process.killed"
    LEDGER_ENTRY = "ledger.entry"
    PLUGIN_LOADED = "plugin.loaded"
    PLUGIN_REJECTED = "plugin.rejected"
    RECEIPT_CREATED = "receipt.created"
    AEGIS_ALERT = "aegis.alert"
    SCAN_COMPLETED = "scan.completed"
    KEY_ROTATION = "key.rotation"
    CRQC_ALERT = "crqc.alert"
    DEPLOYMENT_STEP = "deployment.step"


_bus: Optional[EventBus] = None


def get_event_bus() -> EventBus:
    """Get or create the global event bus singleton."""
    global _bus
    if _bus is None:
        _bus = EventBus()
    return _bus
