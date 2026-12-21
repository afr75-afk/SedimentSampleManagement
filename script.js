const CSV_PATH = "samples.csv";
const DISPLAY_FIELDS = [
  "SampleLocation",
  "StorageLocation",
  "SampleDate",
  "Quantity"
];
const LABELS = {
  SampleLocation: "Sample Location",
  StorageLocation: "Storage Location",
  SampleDate: "Sample Date",
  Quantity: "Quantity"
};
const HEADER_ALIASES = {
  "Sample ID": "SampleID",
  "Sample Location": "SampleLocation",
  "Storage Location": "StorageLocation",
  "Sample Date": "SampleDate",
  "Date Received": "SampleDate",
  "DateReceived": "SampleDate"
};

const sampleInput = document.getElementById("sampleIDInput");
const searchBtn = document.getElementById("searchBtn");
const statusMessage = document.getElementById("statusMessage");
const resultCard = document.getElementById("resultCard");
const resultTitle = document.getElementById("resultTitle");
const detailsGrid = document.getElementById("detailsGrid");
const lookupCard = document.getElementById("lookupCard");
const qrActions = document.getElementById("qrActions");
const manualModeBtn = document.getElementById("manualModeBtn");

let sampleRows = [];

function setStatus(message, type = "") {
  statusMessage.textContent = message;
  statusMessage.className = `status ${type}`.trim();
}

function escapeHTML(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function normalizeHeader(header) {
  const cleaned = header.replace(/^\uFEFF/, "").trim();
  return HEADER_ALIASES[cleaned] || cleaned;
}

function parseCSV(csvText) {
  const rows = [];
  let currentRow = [];
  let currentCell = "";
  let inQuotes = false;

  for (let i = 0; i < csvText.length; i += 1) {
    const char = csvText[i];
    const nextChar = csvText[i + 1];

    if (char === '"') {
      if (inQuotes && nextChar === '"') {
        currentCell += '"';
        i += 1;
      } else {
        inQuotes = !inQuotes;
      }
      continue;
    }

    if (!inQuotes && char === ",") {
      currentRow.push(currentCell);
      currentCell = "";
      continue;
    }

    if (!inQuotes && (char === "\n" || char === "\r")) {
      if (char === "\r" && nextChar === "\n") {
        i += 1;
      }
      currentRow.push(currentCell);
      rows.push(currentRow);
      currentRow = [];
      currentCell = "";
      continue;
    }

    currentCell += char;
  }

  if (currentCell !== "" || currentRow.length > 0) {
    currentRow.push(currentCell);
    rows.push(currentRow);
  }

  return rows;
}

function parseSampleRows(csvText) {
  const table = parseCSV(csvText);
  if (!table.length) {
    return [];
  }

  const headers = table[0].map(normalizeHeader);
  return table.slice(1)
    .filter((row) => row.some((cell) => String(cell).trim()))
    .map((row) => Object.fromEntries(
      headers.map((header, index) => [header, (row[index] || "").trim()])
    ));
}

function renderRecord(record) {
  const sampleId = record.SampleID || "Unknown Sample";
  resultTitle.textContent = `Sample: ${sampleId}`;

  detailsGrid.innerHTML = DISPLAY_FIELDS
    .map((field) => `
      <div class="detail-row">
        <div class="detail-key">${escapeHTML(LABELS[field])}</div>
        <div class="detail-value">${escapeHTML(record[field] || "-")}</div>
      </div>
    `)
    .join("");

  resultCard.classList.remove("hidden");
}

function clearRecord() {
  detailsGrid.innerHTML = "";
  resultCard.classList.add("hidden");
}

function findBySampleId(sampleId) {
  const target = sampleId.trim().toLowerCase();
  return sampleRows.find(
    (row) => String(row.SampleID || "").trim().toLowerCase() === target
  );
}

function lookupByInput() {
  const sampleId = sampleInput.value.trim();
  if (!sampleId) {
    clearRecord();
    setStatus("Enter a Sample ID to search.", "warn");
    return;
  }

  const record = findBySampleId(sampleId);
  if (!record) {
    clearRecord();
    setStatus("Sample not found.", "bad");
    return;
  }

  renderRecord(record);
  setStatus("Sample loaded.", "ok");
}

async function loadSamples() {
  setStatus("Loading sample list...");

  try {
    const response = await fetch(CSV_PATH, { cache: "no-store" });
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    sampleRows = parseSampleRows(await response.text());
    if (!sampleRows.length) {
      setStatus("Sample file loaded, but no records were found.", "warn");
      return;
    }

    setStatus(`Loaded ${sampleRows.length} sample records.`, "ok");
  } catch (error) {
    clearRecord();
    setStatus("Could not load samples.csv. Check the file path or web server.", "bad");
    console.error("Error loading samples.csv:", error);
  }
}

function readUrlSampleId() {
  const params = new URLSearchParams(window.location.search);
  for (const key of ["id", "sampleid", "sample", "sid"]) {
    const value = (params.get(key) || "").trim();
    if (value) {
      return value;
    }
  }

  const hash = (window.location.hash || "").replace(/^#/, "");
  const hashParams = new URLSearchParams(hash);
  for (const key of ["id", "sampleid", "sample", "sid"]) {
    const value = (hashParams.get(key) || "").trim();
    if (value) {
      return value;
    }
  }

  return "";
}

function setQrMode(enabled) {
  lookupCard.classList.toggle("hidden", enabled);
  qrActions.classList.toggle("hidden", !enabled);
}

function wireEvents() {
  searchBtn.addEventListener("click", lookupByInput);
  sampleInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
      lookupByInput();
    }
  });
  manualModeBtn.addEventListener("click", () => {
    setQrMode(false);
    setStatus("Manual search mode enabled.", "ok");
    sampleInput.focus();
  });
}

async function init() {
  wireEvents();
  await loadSamples();

  const sampleIdFromUrl = readUrlSampleId();
  if (sampleIdFromUrl) {
    setQrMode(true);
    sampleInput.value = sampleIdFromUrl;
    lookupByInput();
    if (!resultCard.classList.contains("hidden")) {
      setStatus("Sample loaded from QR link.", "ok");
    }
    return;
  }

  setQrMode(false);
}

init();
