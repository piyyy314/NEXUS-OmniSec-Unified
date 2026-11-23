from __future__ import annotations

import io
import os
import secrets
import zipfile
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request, send_file

app = Flask(__name__)
BASE_DIR = Path(\n    os.environ.get("SHADOW313_CORPUS_DIR", str(Path.home() / ".shadow313" / "corpus"))\n).expanduser().resolve()
BASE_DIR.mkdir(parents=True, exist_ok=True)


def resolve_corpus_file(filename: Any) -> Path | None:
    """Resolve a user-supplied filename without allowing path traversal."""
    if not isinstance(filename, str) or not filename.strip():
        return None

    target = (BASE_DIR / filename.strip()).resolve()
    try:
        target.relative_to(BASE_DIR)
    except ValueError:
        return None
    return target


def generate_samples(base_dir: Path, count: int = 10) -> list[str]:
    files: list[str] = []
    for index in range(count):
        filename = f"sample_{index}.txt"
        path = base_dir / filename
        path.write_text(
            f"echo 'Synthetic malware sample {index}'\n",
            encoding="utf-8",
        )
        files.append(filename)
    return files


@app.post("/generate")
def generate():
    data = request.get_json(silent=True) or {}
    try:
        count = int(data.get("count", 10))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "count must be an integer"}), 400

    if not 1 <= count <= 100:
        return jsonify({"ok": False, "error": "count must be between 1 and 100"}), 400

    files = generate_samples(BASE_DIR, count)
    return jsonify({"ok": True, "files": files})


@app.get("/list_files")
def list_files():
    files = sorted(
        path.name for path in BASE_DIR.iterdir()
        if path.is_file() and resolve_corpus_file(path.name) == path.resolve()
    )
    return jsonify({"files": files})


@app.post("/preview_file")
def preview_file():
    data = request.get_json(silent=True) or {}
    target = resolve_corpus_file(data.get("filename"))
    if target is None or not target.is_file():
        return jsonify({"ok": False, "error": "File not found"}), 404

    return jsonify({
        "ok": True,
        "file": target.name,
        "sample": target.read_text(encoding="utf-8", errors="replace"),
    })


@app.post("/download_file")
def download_file():
    data = request.get_json(silent=True) or {}
    target = resolve_corpus_file(data.get("filename"))
    if target is None or not target.is_file():
        return jsonify({"ok": False, "error": "File not found"}), 404

    return send_file(
        target,
        as_attachment=True,
        download_name=target.name,
        mimetype="text/plain",
    )


@app.post("/download_zip")
def download_zip():
    data = request.get_json(silent=True) or {}
    filenames = data.get("files", [])
    if not isinstance(filenames, list) or len(filenames) > 100:
        return jsonify({"ok": False, "error": "files must be a list of at most 100 names"}), 400

    selected = [
        target for name in filenames
        if (target := resolve_corpus_file(name)) is not None and target.is_file()
    ]
    if not selected:
        return jsonify({"ok": False, "error": "No valid files were selected"}), 400

    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zip_file:
        for target in selected:
            zip_file.write(target, arcname=target.name)
    archive.seek(0)

    return send_file(
        archive,
        as_attachment=True,
        download_name="selected_samples.zip",
        mimetype="application/zip",
    )


@app.post("/preview_selected")
def preview_selected():
    data = request.get_json(silent=True) or {}
    filenames = data.get("files", [])
    if not isinstance(filenames, list) or len(filenames) > 100:
        return jsonify({"ok": False, "error": "files must be a list of at most 100 names"}), 400

    samples = []
    for filename in filenames:
        target = resolve_corpus_file(filename)
        if target is not None and target.is_file():
            samples.append({
                "file": target.name,
                "sample": target.read_text(encoding="utf-8", errors="replace"),
            })
    return jsonify({"ok": True, "samples": samples})


# ---------------- Quantum Module ----------------
def quantum_random_bits(count: int = 8) -> list[int]:
    bounded_count = max(1, min(int(count), 128))
    return [secrets.choice((0, 1)) for _ in range(bounded_count)]


def grover_search(dataset: list[int], target: int) -> int | None:
    """Small classical placeholder for the UI's Grover-search demonstration."""
    return target if target in dataset else None


@app.get("/quantum_random")
def quantum_random():
    return jsonify({"random_bits": quantum_random_bits(16), "source": "OS-backed CSPRNG; not quantum hardware"})


@app.get("/quantum_search")
def quantum_search():
    dataset = list(range(100))
    target = secrets.randbelow(len(dataset))
    found = grover_search(dataset, target)
    return jsonify({"target": target, "found": found, "simulation": "classical-demo"})


# ---------------- Analytics Module ----------------
def forecast_data_growth():
    growth = {"2025": 175, "2030": 400, "2035": 800}
    insights = [
        "Healthcare: exponential genomic and patient data",
        "Finance: real-time transaction analytics",
        "Cybersecurity: threat intelligence at exabyte scale",
    ]
    return {"growth_zettabytes": growth, "insights": insights}


@app.get("/data_forecast")
def data_forecast():
    return jsonify(forecast_data_growth())


# ---------------- Embedded HTML ----------------
INDEX_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Quantum Corpus Analytics App</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 20px; background: #101827; color: #e5e7eb; }
    nav { margin-bottom: 20px; display: flex; flex-wrap: wrap; gap: 8px; }
    button { cursor: pointer; padding: 8px 12px; border-radius: 6px; border: 1px solid #475569; background: #1e293b; color: #e5e7eb; }
    button:hover { background: #334155; }
    input, select { padding: 8px; border-radius: 6px; border: 1px solid #475569; background: #0f172a; color: #e5e7eb; }
    .tab { display: none; }
    .tab.active { display: block; }
    .panel { padding: 16px; border: 1px solid #334155; border-radius: 10px; margin: 12px 0; }
    .modal { display: none; position: fixed; inset: 0; overflow: auto; padding: 5vh 5vw; background: rgba(0,0,0,.75); }
    .modal-content { background: #111827; border: 1px solid #475569; border-radius: 12px; margin: auto; padding: 20px; max-width: 900px; }
    pre { background: #020617; padding: 12px; overflow: auto; white-space: pre-wrap; overflow-wrap: anywhere; }
    .light { background: #f8fafc; color: #0f172a; }
    .light .panel, .light .modal-content { background: #fff; }
    .light pre { background: #e2e8f0; }
    .row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 10px 0; }
    #status { min-height: 1.5em; color: #93c5fd; }
  </style>
</head>
<body>
  <h1>Quantum Corpus Analytics App</h1>
  <p>Local demonstration interface for synthetic corpus samples, classical simulations, and analytics. The random-bit endpoint uses the operating system CSPRNG, not quantum hardware.</p>
  <p id="status" role="status" aria-live="polite"></p>
  <nav>
    <button onclick="showTab('corpus')">Corpus Builder</button>
    <button onclick="showTab('quantum')">Quantum Simulation</button>
    <button onclick="showTab('analytics')">Analytics Dashboard</button>
  </nav>

  <section id="corpus" class="tab active panel">
    <h2>Corpus Builder</h2>
    <div class="row">
      <label for="sampleCount">Number of samples:</label>
      <input id="sampleCount" type="number" min="1" max="100" value="5">
      <button onclick="generateCorpus()">Generate Corpus</button>
      <button onclick="openPreview()">Browse Samples</button>
    </div>
  </section>

  <section id="quantum" class="tab panel">
    <h2>Quantum Simulation</h2>
    <div class="row">
      <button onclick="getQuantumRandom()">Generate CSPRNG Bits (Demo)</button>
      <button onclick="runGroverSearch()">Run Search Demonstration</button>
    </div>
    <pre id="quantumOutput"></pre>
  </section>

  <section id="analytics" class="tab panel">
    <h2>Analytics Dashboard</h2>
    <button onclick="getForecast()">Forecast Data Growth</button>
    <pre id="analyticsOutput"></pre>
  </section>

  <div id="previewModal" class="modal" role="dialog" aria-modal="true" aria-labelledby="previewTitle">
    <div class="modal-content">
      <div class="row">
        <h2 id="previewTitle">Sample Preview</h2>
        <button onclick="closePreview()">Close</button>
      </div>
      <p id="previewFile"></p>
      <pre><code id="previewBox"></code></pre>
      <div class="row">
        <label for="filterBox">Filter files:</label>
        <input id="filterBox" type="text" placeholder="Type to filter..." oninput="filterFiles()">
      </div>
      <div class="row">
        <label for="fileDropdown">Select files:</label>
        <select id="fileDropdown" multiple size="8" style="min-width: 260px"></select>
      </div>
      <div class="row">
        <button onclick="openSelectedFile()">Open Selected</button>
        <button onclick="downloadSample()">Download This Sample</button>
        <button onclick="downloadSelectedZip()">Download Selected as ZIP</button>
        <button onclick="previewSelectedFiles()">Preview All Selected</button>
      </div>
      <div class="row">
        <button onclick="copyPreview()">Copy Preview</button>
        <button onclick="clearPreview()">Clear Preview</button>
        <button onclick="toggleTheme()">Toggle Theme</button>
        <button onclick="nextSample()">Next Sample</button>
      </div>
      <pre id="selectedPreview"></pre>
    </div>
  </div>

<script>
const byId = (id) => document.getElementById(id);
async function requestJson(url, options = {}) {
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || `Request failed: ${response.status}`);
  return data;
}
function showStatus(message) { byId("status").textContent = message; }
function showTab(id) {
  document.querySelectorAll(".tab").forEach(tab => tab.classList.remove("active"));
  byId(id).classList.add("active");
}
async function generateCorpus() {
  try {
    const count = Number(byId("sampleCount").value);
    const data = await requestJson("/generate", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({count})
    });
    showStatus(`Generated ${data.files.length} sample files.`);
    await refreshFileList();
  } catch (error) { showStatus(error.message); }
}
async function refreshFileList() {
  const data = await requestJson("/list_files");
  const dropdown = byId("fileDropdown");
  dropdown.replaceChildren();
  data.files.forEach(filename => {
    const option = document.createElement("option");
    option.value = filename;
    option.textContent = filename;
    dropdown.appendChild(option);
  });
  return data.files;
}
async function openPreview() {
  try {
    const files = await refreshFileList();
    byId("previewModal").style.display = "block";
    if (files.length) await nextSample();
    else showStatus("No samples yet. Generate a corpus first.");
  } catch (error) { showStatus(error.message); }
}
function closePreview() { byId("previewModal").style.display = "none"; }
function selectedFiles() {
  return Array.from(byId("fileDropdown").selectedOptions).map(option => option.value);
}
async function loadPreview(filename) {
  const data = await requestJson("/preview_file", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({filename})
  });
  byId("previewFile").textContent = data.file;
  byId("previewBox").textContent = data.sample;
  byId("selectedPreview").textContent = "";
}
async function nextSample() {
  try {
    const files = await refreshFileList();
    if (!files.length) { showStatus("No sample files available."); return; }
    await loadPreview(files[Math.floor(Math.random() * files.length)]);
  } catch (error) { showStatus(error.message); }
}
async function openSelectedFile() {
  const files = selectedFiles();
  if (!files.length) { showStatus("Select a file first."); return; }
  try { await loadPreview(files[0]); } catch (error) { showStatus(error.message); }
}
async function previewSelectedFiles() {
  const files = selectedFiles();
  if (!files.length) { showStatus("Select one or more files first."); return; }
  try {
    const data = await requestJson("/preview_selected", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({files})
    });
    byId("selectedPreview").textContent = data.samples.map(item => `File: ${item.file}\n${item.sample}`).join("\n\n");
  } catch (error) { showStatus(error.message); }
}
function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}
async function downloadSample() {
  const filename = byId("previewFile").textContent;
  if (!filename) { showStatus("Open a sample first."); return; }
  try {
    const response = await fetch("/download_file", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({filename})
    });
    if (!response.ok) throw new Error("Download failed.");
    downloadBlob(await response.blob(), filename);
  } catch (error) { showStatus(error.message); }
}
async function downloadSelectedZip() {
  const files = selectedFiles();
  if (!files.length) { showStatus("Select files first."); return; }
  try {
    const response = await fetch("/download_zip", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({files})
    });
    if (!response.ok) {
      const data = await response.json();
      throw new Error(data.error || "ZIP download failed.");
    }
    downloadBlob(await response.blob(), "selected_samples.zip");
  } catch (error) { showStatus(error.message); }
}
async function getQuantumRandom() {
  try {
    const data = await requestJson("/quantum_random");
    byId("quantumOutput").textContent = JSON.stringify(data, null, 2);
  } catch (error) { showStatus(error.message); }
}
async function runGroverSearch() {
  try {
    const data = await requestJson("/quantum_search");
    byId("quantumOutput").textContent = JSON.stringify(data, null, 2);
  } catch (error) { showStatus(error.message); }
}
async function getForecast() {
  try {
    const data = await requestJson("/data_forecast");
    byId("analyticsOutput").textContent = JSON.stringify(data, null, 2);
  } catch (error) { showStatus(error.message); }
}
async function copyPreview() {
  try {
    await navigator.clipboard.writeText(byId("previewBox").textContent);
    showStatus("Preview copied.");
  } catch (error) { showStatus("Clipboard access is unavailable in this browser."); }
}
function clearPreview() {
  byId("previewFile").textContent = "";
  byId("previewBox").textContent = "";
  byId("selectedPreview").textContent = "";
}
function toggleTheme() { document.body.classList.toggle("light"); }
function filterFiles() {
  const query = byId("filterBox").value.toLowerCase();
  Array.from(byId("fileDropdown").options).forEach(option => {
    option.hidden = !option.textContent.toLowerCase().includes(query);
  });
}
</script>
</body>
</html>
"""


@app.get("/")
def index():
    return INDEX_HTML


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
