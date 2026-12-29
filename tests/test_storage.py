import pytest
from tracker.storage import Storage
from tracker.models import User, Project, Task


@pytest.fixture
def tmp_storage(tmp_path):
    db = tmp_path / "db.json"
    return Storage(str(db))


def test_save_and_load(tmp_storage):
    u = User("Alex")
    p = Project("CLI", "Alex")
    t = Task("T1", "2026-01-01")
    p.add_task(t)
    u.add_project(p)
    tmp_storage.users.append(u)
    tmp_storage.save()

    reloaded = Storage(tmp_storage.path)
    assert len(reloaded.users) == 1
    assert reloaded.users[0].projects[0].tasks[0].title == "T1"


def test_load_missing_file(tmp_path):
    s = Storage(str(tmp_path / "nope.json"))
    assert s.users == []
