const sourceLangEl = document.getElementById("source-lang");
const targetLangEl = document.getElementById("target-lang");
const swapBtn = document.getElementById("swap-btn");
const sourceTextEl = document.getElementById("source-text");
const translatedOutputEl = document.getElementById("translated-output");
const translateBtn = document.getElementById("translate-btn");
const clearBtn = document.getElementById("clear-btn");
const copyBtn = document.getElementById("copy-btn");
const speakSourceBtn = document.getElementById("speak-source-btn");
const speakTargetBtn = document.getElementById("speak-target-btn");
const charCountEl = document.getElementById("char-count");
const detectedBadgeEl = document.getElementById("detected-badge");
const providerBadgeEl = document.getElementById("provider-badge");
const statusMsgEl = document.getElementById("status-msg");

let languagesMap = {};
let lastTranslatedText = "";

async function loadLanguages() {
  try {
    const res = await fetch("/api/languages");
    const data = await res.json();
    const langs = data.languages || [];

    sourceLangEl.innerHTML = "";
    targetLangEl.innerHTML = "";

    for (const lang of langs) {
      languagesMap[lang.code] = lang;

      const srcOpt = document.createElement("option");
      srcOpt.value = lang.code;
      srcOpt.textContent = lang.name;
      sourceLangEl.appendChild(srcOpt);

      if (lang.code !== "auto") {
        const tgtOpt = document.createElement("option");
        tgtOpt.value = lang.code;
        tgtOpt.textContent = lang.name;
        targetLangEl.appendChild(tgtOpt);
      }
    }

    sourceLangEl.value = "auto";
    targetLangEl.value = "ur";
  } catch (err) {
    setStatus("Failed to load languages.", "error");
  }
}

function setStatus(message, type = "") {
  statusMsgEl.textContent = message;
  statusMsgEl.className = `status-msg ${type}`.trim();
}

function updateCharCount() {
  charCountEl.textContent = `${sourceTextEl.value.length} / 5000`;
}

async function performTranslation() {
  const text = sourceTextEl.value.trim();
  if (!text) {
    setStatus("Please enter text to translate.", "error");
    return;
  }

  translateBtn.disabled = true;
  translateBtn.textContent = "Translating...";
  setStatus("Calling translation API...");
  detectedBadgeEl.classList.add("hidden");
  providerBadgeEl.classList.add("hidden");

  try {
    const res = await fetch("/api/translate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text,
        source: sourceLangEl.value,
        target: targetLangEl.value,
      }),
    });

    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.error || "Translation failed.");
    }

    lastTranslatedText = data.translated_text || "";
    translatedOutputEl.textContent = lastTranslatedText;
    copyBtn.disabled = !lastTranslatedText;
    speakTargetBtn.disabled = !lastTranslatedText;

    if (data.detected_source) {
      const detectedName =
        (languagesMap[data.detected_source] && languagesMap[data.detected_source].name) ||
        data.detected_source;
      detectedBadgeEl.textContent = `Detected: ${detectedName}`;
      detectedBadgeEl.classList.remove("hidden");
    }

    if (data.provider) {
      providerBadgeEl.textContent = data.provider;
      providerBadgeEl.classList.remove("hidden");
    }

    setStatus("Translated successfully", "success");
  } catch (err) {
    lastTranslatedText = "";
    translatedOutputEl.innerHTML = '<span class="placeholder">Translation unavailable.</span>';
    copyBtn.disabled = true;
    speakTargetBtn.disabled = true;
    setStatus(err.message, "error");
  } finally {
    translateBtn.disabled = false;
    translateBtn.textContent = "Translate Text";
  }
}

function speakText(text, langCode) {
  if (!("speechSynthesis" in window)) {
    setStatus("Text-to-speech is not supported in this browser.", "error");
    return;
  }
  if (!text.trim()) return;

  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  const langInfo = languagesMap[langCode];
  if (langInfo && langInfo.tts) {
    utterance.lang = langInfo.tts;
  }
  window.speechSynthesis.speak(utterance);
}

swapBtn.addEventListener("click", () => {
  if (sourceLangEl.value === "auto") {
    sourceLangEl.value = targetLangEl.value;
    targetLangEl.value = "en";
  } else {
    const prevSource = sourceLangEl.value;
    sourceLangEl.value = targetLangEl.value;
    targetLangEl.value = prevSource;
  }

  if (lastTranslatedText) {
    sourceTextEl.value = lastTranslatedText;
    updateCharCount();
    performTranslation();
  }
});

clearBtn.addEventListener("click", () => {
  sourceTextEl.value = "";
  lastTranslatedText = "";
  translatedOutputEl.innerHTML = '<span class="placeholder">Your translation will appear here...</span>';
  copyBtn.disabled = true;
  speakTargetBtn.disabled = true;
  detectedBadgeEl.classList.add("hidden");
  providerBadgeEl.classList.add("hidden");
  setStatus("");
  updateCharCount();
});

copyBtn.addEventListener("click", async () => {
  if (!lastTranslatedText) return;
  try {
    await navigator.clipboard.writeText(lastTranslatedText);
    setStatus("Copied to clipboard!", "success");
  } catch {
    setStatus("Unable to copy to clipboard.", "error");
  }
});

speakSourceBtn.addEventListener("click", () => {
  speakText(sourceTextEl.value, sourceLangEl.value);
});

speakTargetBtn.addEventListener("click", () => {
  speakText(lastTranslatedText, targetLangEl.value);
});

sourceTextEl.addEventListener("input", updateCharCount);
sourceTextEl.addEventListener("keydown", (e) => {
  if (e.ctrlKey && e.key === "Enter") {
    performTranslation();
  }
});

translateBtn.addEventListener("click", performTranslation);

loadLanguages();
updateCharCount();
