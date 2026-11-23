from arsenal import Final_app


def test_corpus_path_resolver_rejects_traversal(tmp_path, monkeypatch):
    monkeypatch.setattr(Final_app, "BASE_DIR", tmp_path.resolve())

    assert Final_app.resolve_corpus_file("../outside.txt") is None
    assert Final_app.resolve_corpus_file("/etc/passwd") is None


def test_corpus_path_resolver_accepts_files_inside_corpus(tmp_path, monkeypatch):
    monkeypatch.setattr(Final_app, "BASE_DIR", tmp_path.resolve())
    sample = tmp_path / "sample.txt"
    sample.write_text("safe sample", encoding="utf-8")

    assert Final_app.resolve_corpus_file("sample.txt") == sample.resolve()


def test_preview_and_download_routes_reject_path_traversal(tmp_path, monkeypatch):
    monkeypatch.setattr(Final_app, "BASE_DIR", tmp_path.resolve())
    client = Final_app.app.test_client()

    preview = client.post("/preview_file", json={"filename": "../../etc/passwd"})
    download = client.post("/download_file", json={"filename": "../../etc/passwd"})
    archive = client.post("/download_zip", json={"files": ["../../etc/passwd"]})

    assert preview.status_code == 404
    assert download.status_code == 404
    assert archive.status_code == 400


def test_generate_route_bounds_requested_sample_count(tmp_path, monkeypatch):
    monkeypatch.setattr(Final_app, "BASE_DIR", tmp_path.resolve())
    client = Final_app.app.test_client()

    assert client.post("/generate", json={"count": 101}).status_code == 400
    response = client.post("/generate", json={"count": 2})

    assert response.status_code == 200
    assert response.get_json()["files"] == ["sample_0.txt", "sample_1.txt"]


def test_random_bit_endpoint_discloses_csprng_source():
    response = Final_app.app.test_client().get("/quantum_random")

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["source"] == "OS-backed CSPRNG; not quantum hardware"
    assert set(payload["random_bits"]).issubset({0, 1})
