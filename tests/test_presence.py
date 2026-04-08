from human_detection.presence import PresenceTracker


def test_presence_requires_multiple_positive_cycles() -> None:
    tracker = PresenceTracker(confirm_frames=2, absence_seconds=2.0)

    first = tracker.update(person_count=1, now=0.0)
    assert not first.occupied
    assert not first.changed

    second = tracker.update(person_count=1, now=0.2)
    assert second.occupied
    assert second.changed
    assert second.status_text == "SALA OCUPADA"


def test_presence_turns_empty_after_timeout() -> None:
    tracker = PresenceTracker(confirm_frames=1, absence_seconds=2.0)

    tracker.update(person_count=1, now=0.0)
    still_occupied = tracker.update(person_count=0, now=1.0)
    assert still_occupied.occupied
    assert not still_occupied.changed

    now_empty = tracker.update(person_count=0, now=2.1)
    assert not now_empty.occupied
    assert now_empty.changed
    assert now_empty.status_text == "SALA VACIA"


def test_presence_tracker_rejects_invalid_parameters() -> None:
    try:
        PresenceTracker(confirm_frames=0, absence_seconds=1.0)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError for confirm_frames < 1")
