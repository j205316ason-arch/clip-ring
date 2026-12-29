from clip_ring.cli.main import main
from clip_ring.core.record import ClipboardRecord
from clip_ring.core.storage import JsonStorage


def test_list_abbreviates_only_the_displayed_file_path(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("CLIP_RING_HOME", str(tmp_path))
    path = "/projects/" + "nested/" * 24 + "report.txt"
    payload = {
        "path": path,
        "name": "report.txt",
        "size": 1234,
        "mtime": 123.5,
        "policy": "metadata_only",
    }
    storage = JsonStorage()
    history = storage.load()
    history.add(ClipboardRecord(kind="file", payload=payload))
    storage.save(history)

    main(["list"])
    output = capsys.readouterr().out
    assert path not in output
    assert "/projects/" in output and "..." in output and "/report.txt" in output
    for key in ("name", "size", "mtime", "policy"):
        assert f"{key!r}: {payload[key]!r}" in output
    assert storage.load().list()[0].payload == payload

    main(["list", "--full-paths"])
    assert path in capsys.readouterr().out


def test_list_keeps_short_paths_and_text_intact(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("CLIP_RING_HOME", str(tmp_path))
    storage = JsonStorage()
    history = storage.load()
    text = "sample " * 20
    history.add(ClipboardRecord(kind="file", payload={"path": "notes.txt"}))
    history.add(ClipboardRecord(kind="text", payload={"text": text}))
    storage.save(history)

    main(["list"])
    output = capsys.readouterr().out
    assert "notes.txt" in output
    assert text in output
