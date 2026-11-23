"""Tests for the implemented Shadow313 v4 asynchronous event bus."""
from __future__ import annotations

import asyncio

from shadow313.v4.core.event_bus import Event, EventBus, Topics, get_event_bus


def test_event_defaults_and_custom_fields():
    default_event = Event(topic="generic", payload={})
    assert default_event.source == ""
    assert default_event.event_id.startswith("evt-")
    assert default_event.timestamp

    event = Event(topic=Topics.THREAT_DETECTED, payload={"pid": 123}, source="detector", priority=2)
    assert event.payload == {"pid": 123}
    assert event.source == "detector"
    assert event.priority == 2


def test_subscribe_decorator_and_async_dispatch():
    async def scenario():
        bus = EventBus()
        received = []

        @bus.subscribe("threat.detected")
        async def handler(event):
            received.append(event)

        event = Event(topic="threat.detected", payload={"pid": 7})
        await bus._dispatch(event)
        assert received == [event]

    asyncio.run(scenario())


def test_sync_and_async_subscribers_and_wildcard():
    async def scenario():
        bus = EventBus()
        received = []

        bus.subscribe_fn("scan.completed", lambda event: received.append(("specific", event)))
        bus.subscribe_fn("*", lambda event: received.append(("wildcard", event)))
        await bus._dispatch(Event(topic="scan.completed", payload={"ok": True}))
        assert [kind for kind, _ in received] == ["specific", "wildcard"]

    asyncio.run(scenario())


def test_wildcard_dispatch_does_not_mutate_topic_subscribers():
    async def scenario():
        bus = EventBus()
        received = []
        bus.subscribe_fn("topic", lambda event: received.append("specific"))
        bus.subscribe_fn("*", lambda event: received.append("wildcard"))
        event = Event(topic="topic", payload=None)
        await bus._dispatch(event)
        await bus._dispatch(event)
        assert received == ["specific", "wildcard", "specific", "wildcard"]
        assert bus.status()["subscribers"] == {"topic": 1, "*": 1}

    asyncio.run(scenario())


def test_handler_failure_is_counted_and_does_not_stop_dispatch():
    async def scenario():
        bus = EventBus()
        received = []

        def broken(_event):
            raise ValueError("expected test failure")

        bus.subscribe_fn("topic", broken)
        bus.subscribe_fn("topic", lambda event: received.append(event.topic))
        await bus._dispatch(Event(topic="topic", payload=None))
        assert received == ["topic"]
        assert bus.status()["errors_total"] == 1

    asyncio.run(scenario())


def test_publish_queues_event_and_updates_metrics():
    async def scenario():
        bus = EventBus()
        event = Event(topic="queued", payload=1)
        await bus.publish(event)
        assert await bus._queue.get() == event
        bus._queue.task_done()
        assert bus.status()["events_total"] == 1
        assert bus.status()["queue_size"] == 0

    asyncio.run(scenario())


def test_publish_sync_queues_event():
    bus = EventBus()
    event = Event(topic="sync", payload=2)
    bus.publish_sync(event)
    assert bus._queue.get_nowait() == event
    assert bus.status()["events_total"] == 1


def test_event_bus_singleton_and_topics():
    assert get_event_bus() is get_event_bus()
    assert Topics.THREAT_DETECTED == "threat.detected"
    assert Topics.RECEIPT_CREATED == "receipt.created"
