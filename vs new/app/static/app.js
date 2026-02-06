const dropzone = document.getElementById("dropzone");
const fileInput = document.getElementById("fileInput");
const uploadBtn = document.getElementById("uploadBtn");
const fileName = document.getElementById("fileName");
const tokenInput = document.getElementById("token");
const result = document.getElementById("result");
const statusLine = document.getElementById("status");
const urlInput = document.getElementById("urlInput");
const urlBtn = document.getElementById("urlBtn");
const urlStatus = document.getElementById("urlStatus");
const copyBtn = document.getElementById("copyBtn");
const csvBtn = document.getElementById("csvBtn");
const copyStatus = document.getElementById("copyStatus");
const audioPreview = document.getElementById("audioPreview");
const waveform = document.getElementById("waveform");
const previewStatus = document.getElementById("previewStatus");
const spinner = document.getElementById("spinner");
const progressBar = document.getElementById("progressBar");
const batchStatus = document.getElementById("batchStatus");

let selectedFiles = [];
let lastResult = {};
let batchMap = new Map();

const setStatus = (message, type) => {
  statusLine.textContent = message;
  statusLine.classList.remove("error", "success");
  if (type) {
    statusLine.classList.add(type);
  }
};

const showResult = (data) => {
  lastResult = data;
  result.textContent = JSON.stringify(data, null, 2);
};

const setBusy = (isBusy) => {
  uploadBtn.disabled = isBusy;
  urlBtn.disabled = isBusy;
  spinner.classList.toggle("active", isBusy);
};

dropzone.addEventListener("click", () => fileInput.click());

fileInput.addEventListener("change", (event) => {
  const files = Array.from(event.target.files || []);
  if (files.length > 0) {
    selectedFiles = files;
    fileName.textContent =
      files.length === 1 ? files[0].name : `${files.length} files selected`;
    previewFile(files[0]);
    seedBatchStatus(files);
  }
});

dropzone.addEventListener("dragover", (event) => {
  event.preventDefault();
  dropzone.classList.add("dragover");
});

dropzone.addEventListener("dragleave", () => {
  dropzone.classList.remove("dragover");
});

dropzone.addEventListener("drop", (event) => {
  event.preventDefault();
  dropzone.classList.remove("dragover");
  const files = Array.from(event.dataTransfer.files || []);
  if (files.length > 0) {
    selectedFiles = files;
    fileName.textContent =
      files.length === 1 ? files[0].name : `${files.length} files selected`;
    previewFile(files[0]);
    seedBatchStatus(files);
  }
});

const seedBatchStatus = (files) => {
  batchMap = new Map(
    files.map((file) => [
      file.name,
      { status: "queued", response: null, ok: null },
    ])
  );
  renderBatchStatus();
  progressBar.style.width = "0%";
};

const renderBatchStatus = () => {
  batchStatus.innerHTML = "";
  batchMap.forEach((entry, name) => {
    const item = document.createElement("div");
    item.className = "batch-item";
    item.innerHTML = `
      <span>${name}</span>
      <span class="badge-status ${entry.status}">${entry.status}</span>
    `;
    batchStatus.appendChild(item);
  });
};

const updateProgress = () => {
  const total = batchMap.size;
  const done = Array.from(batchMap.values()).filter(
    (item) => item.status === "done" || item.status === "error"
  ).length;
  const percent = total === 0 ? 0 : Math.round((done / total) * 100);
  progressBar.style.width = `${percent}%`;
};

const previewFile = async (file) => {
  if (!file) {
    previewStatus.textContent = "No preview available.";
    return;
  }

  const url = URL.createObjectURL(file);
  audioPreview.src = url;
  previewStatus.textContent = "Generating waveform preview...";

  try {
    const arrayBuffer = await file.arrayBuffer();
    await drawWaveform(arrayBuffer);
    previewStatus.textContent = "Preview ready.";
  } catch (error) {
    previewStatus.textContent = "Waveform preview unavailable.";
  }
};

const drawWaveform = async (arrayBuffer) => {
  const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  const audioBuffer = await audioCtx.decodeAudioData(arrayBuffer);
  const rawData = audioBuffer.getChannelData(0);
  const canvasCtx = waveform.getContext("2d");
  const width = waveform.width;
  const height = waveform.height;

  canvasCtx.clearRect(0, 0, width, height);
  canvasCtx.fillStyle = "rgba(22, 24, 44, 0.8)";
  canvasCtx.fillRect(0, 0, width, height);
  canvasCtx.strokeStyle = "#6ad4dd";
  canvasCtx.lineWidth = 2;
  canvasCtx.beginPath();

  const step = Math.ceil(rawData.length / width);
  for (let x = 0; x < width; x += 1) {
    const start = x * step;
    const end = Math.min(start + step, rawData.length);
    let min = 1.0;
    let max = -1.0;
    for (let i = start; i < end; i += 1) {
      const value = rawData[i];
      if (value < min) min = value;
      if (value > max) max = value;
    }
    const yMin = (1 + min) * (height / 2);
    const yMax = (1 + max) * (height / 2);
    canvasCtx.moveTo(x, yMin);
    canvasCtx.lineTo(x, yMax);
  }
  canvasCtx.stroke();
  audioCtx.close();
};

uploadBtn.addEventListener("click", async () => {
  if (selectedFiles.length === 0) {
    setStatus("Please choose a file first.", "error");
    return;
  }

  setBusy(true);
  setStatus("Uploading file(s)...", "");

  const results = [];
  try {
    const tasks = selectedFiles.map((file) => runDetect(file, results));
    await Promise.all(tasks);

    showResult(results);
    const hasError = results.some((item) => !item.ok);
    if (hasError) {
      setStatus("Some files failed. See response.", "error");
    } else {
      setStatus("Detection complete.", "success");
    }
  } catch (error) {
    setStatus("Network error. Check the API server.", "error");
  } finally {
    setBusy(false);
  }
});

const runDetect = async (file, results) => {
  batchMap.set(file.name, { status: "uploading", response: null, ok: null });
  renderBatchStatus();

  const formData = new FormData();
  formData.append("file", file);

  try {
    const response = await fetch("/v1/detect", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${tokenInput.value.trim()}`,
      },
      body: formData,
    });

    const data = await response.json();
    const ok = response.ok;
    batchMap.set(file.name, { status: ok ? "done" : "error", response: data, ok });
    results.push({ file: file.name, response: data, ok });
  } catch (error) {
    batchMap.set(file.name, {
      status: "error",
      response: { detail: "Network error" },
      ok: false,
    });
    results.push({
      file: file.name,
      response: { detail: "Network error" },
      ok: false,
    });
  } finally {
    renderBatchStatus();
    updateProgress();
  }
};

urlBtn.addEventListener("click", async () => {
  const url = urlInput.value.trim();
  if (!url) {
    urlStatus.textContent = "Please enter a URL.";
    urlStatus.classList.add("error");
    return;
  }

  urlStatus.textContent = "Submitting URL...";
  urlStatus.classList.remove("error", "success");
  setBusy(true);

  try {
    await previewUrl(url);
    const response = await fetch("/v1/detect-url", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${tokenInput.value.trim()}`,
      },
      body: JSON.stringify({ url }),
    });

    const data = await response.json();
    showResult(data);

    if (response.ok) {
      urlStatus.textContent = "Detection complete.";
      urlStatus.classList.add("success");
      setStatus("Detection complete.", "success");
    } else {
      urlStatus.textContent = data.detail || "Request failed.";
      urlStatus.classList.add("error");
      setStatus(data.detail || "Request failed.", "error");
    }
  } catch (error) {
    urlStatus.textContent = "Network error.";
    urlStatus.classList.add("error");
    setStatus("Network error. Check the API server.", "error");
  } finally {
    setBusy(false);
  }
});

const previewUrl = async (url) => {
  previewStatus.textContent = "Fetching preview...";
  try {
    const response = await fetch(url);
    const blob = await response.blob();
    const arrayBuffer = await blob.arrayBuffer();
    audioPreview.src = URL.createObjectURL(blob);
    await drawWaveform(arrayBuffer);
    previewStatus.textContent = "Preview ready.";
  } catch (error) {
    previewStatus.textContent = "URL preview unavailable (CORS or format).";
  }
};

copyBtn.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(JSON.stringify(lastResult, null, 2));
    copyStatus.textContent = "Copied.";
    copyStatus.classList.add("success");
  } catch (error) {
    copyStatus.textContent = "Copy failed.";
    copyStatus.classList.add("error");
  }
});

csvBtn.addEventListener("click", () => {
  if (!Array.isArray(lastResult) || lastResult.length === 0) {
    copyStatus.textContent = "No batch results to export.";
    copyStatus.classList.add("error");
    return;
  }

  const header = ["file", "prediction", "confidence", "ok", "detail"];
  const rows = lastResult.map((item) => [
    item.file || "",
    item.response?.prediction || "",
    item.response?.confidence ?? "",
    item.ok ? "true" : "false",
    item.response?.detail || "",
  ]);

  const csv = [header, ...rows]
    .map((row) =>
      row
        .map((cell) => `"${String(cell).replace(/"/g, '""')}"`)
        .join(",")
    )
    .join("\n");

  const blob = new Blob([csv], { type: "text/csv;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "voice-detection-results.csv";
  link.click();
  URL.revokeObjectURL(url);
});
