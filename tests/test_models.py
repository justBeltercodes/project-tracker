from tracker.models import User, Project, Task


def test_user_add_project():
    u = User("Alex")
    p = Project("CLI Tool", "Alex")
    u.add_project(p)
    assert u.get_project("cli tool") is p


def test_task_mark_complete():
    t = Task("Do thing")
    assert not t.completed
    t.mark_complete()
    assert t.completed


def test_contributors_unique():
    t = Task("Do thing")
    t.add_contributor("Alex")
    t.add_contributor("Alex")
    assert t.contributors == ["Alex"]


def test_project_serialization_roundtrip():
    p = Project("CLI", "Alex")
    p.add_task(Task("T1"))
    d = p.to_dict()
    assert d["title"] == "CLI"
    assert len(d["tasks"]) == 1
