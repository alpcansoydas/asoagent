import json

from asoagent.storage.local_fs import LocalFileStorage, slugify


def test_slugify():
    assert slugify("com.facebook.Facebook") == "com.facebook.facebook"
    assert slugify("Fitness App!! 2026") == "fitness-app-2026"
    assert slugify("   ") == "unknown"


def test_save_report_writes_json_file(tmp_path):
    storage = LocalFileStorage(tmp_path)
    path = storage.save_report("competitor_analysis", "com.example.App", {"foo": "bar"})

    written = json.loads(open(path, encoding="utf-8").read())
    assert written == {"foo": "bar"}
    assert "competitor_analysis" in path
    assert "com.example.app" in path


def test_append_and_load_snapshots(tmp_path):
    storage = LocalFileStorage(tmp_path)
    storage.append_snapshot("rankings", "com.example.App/fitness tracker", {"position": 3})
    storage.append_snapshot("rankings", "com.example.App/fitness tracker", {"position": 2})

    history = storage.load_snapshots("rankings", "com.example.App/fitness tracker")
    assert history == [{"position": 3}, {"position": 2}]


def test_load_snapshots_missing_file_returns_empty_list(tmp_path):
    storage = LocalFileStorage(tmp_path)
    assert storage.load_snapshots("rankings", "nonexistent") == []
