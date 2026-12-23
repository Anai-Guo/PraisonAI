"""Plans saved as markdown must keep their timestamps and step statuses."""

from datetime import datetime

import pytest

from praisonaiagents.planning import Plan, PlanStep
from praisonaiagents.planning.storage import PlanStorage


@pytest.fixture
def storage(tmp_path):
    """Ten plans, "p0" being the newest and "p9" the oldest."""
    storage = PlanStorage(base_path=str(tmp_path))
    for n in range(10):
        storage.save_plan(
            Plan(name="demo", id=f"p{9 - n}", created_at=datetime(2026, 1, 1, n))
        )
    return storage


def test_timestamps_survive_markdown():
    plan = Plan(name="demo", created_at=datetime(2026, 1, 1, 9, 30))
    plan.approve()

    loaded = Plan.from_markdown(plan.to_markdown())

    assert loaded.created_at == plan.created_at
    assert loaded.approved_at == plan.approved_at


@pytest.mark.parametrize("value", ["2026-01-01T09:30:00", "'2026-01-01T09:30:00'"])
def test_hand_written_timestamp(value):
    loaded = Plan.from_markdown(f"---\nname: demo\ncreated_at: {value}\n---\n")
    assert loaded.created_at == datetime(2026, 1, 1, 9, 30)


@pytest.mark.parametrize("line", ["", "created_at: null\n", "created_at: someday\n"])
def test_missing_or_invalid_timestamp_falls_back(line):
    loaded = Plan.from_markdown(f"---\nname: demo\n{line}---\n")
    assert isinstance(loaded.created_at, datetime)
    assert loaded.approved_at is None


@pytest.mark.parametrize("status", ["pending", "in_progress", "completed", "skipped"])
def test_step_status_survives_markdown(status):
    plan = Plan(name="demo", steps=[PlanStep(description="Publish docs", status=status)])

    step = Plan.from_markdown(plan.to_markdown()).steps[0]

    assert (step.status, step.description) == (status, "Publish docs")


def test_latest_plan_is_the_newest(storage):
    assert storage.get_latest_plan().id == "p0"


def test_cleanup_keeps_the_newest_plans(storage):
    assert storage.cleanup_old_plans(keep_count=3) == 7
    assert sorted(plan["id"] for plan in storage.list_plans()) == ["p0", "p1", "p2"]
