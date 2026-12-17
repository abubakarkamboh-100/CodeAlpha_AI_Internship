const chatWindow = document.getElementById("chat-window");
const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const promptChipsEl = document.getElementById("prompt-chips");
const nlpBadgeEl = document.getElementById("nlp-badge");

function appendMessage(role, text, meta = null) {
  const row = document.createElement("div");
  row.className = `msg-row ${role}`;

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = role === "user" ? "You" : "AI";

  const bubble = document.createElement("div");
  bubble.className = "bubble";

  const textNode = document.createElement("div");
  textNode.textContent = text;
  bubble.appendChild(textNode);

  if (meta) {
    const metaDiv = document.createElement("div");
    metaDiv.className = "meta-details";

    const pct = Math.round((meta.confidence || 0) * 100);
    const matchInfo = document.createElement("div");
    matchInfo.textContent = meta.matched_question
      ? `Matched FAQ (${pct}% similarity • ${meta.category}): "${meta.matched_question}"`
      : `Similarity score: ${pct}%`;
    metaDiv.appendChild(matchInfo);

    if (Array.isArray(meta.nlp_tokens) && meta.nlp_tokens.length > 0) {
      const tokensInfo = document.createElement("div");
      tokensInfo.textContent = `NLP tokens: [${meta.nlp_tokens.join(", ")}]`;
      metaDiv.appendChild(tokensInfo);
    }

    bubble.appendChild(metaDiv);

    if (Array.isArray(meta.suggestions) && meta.suggestions.length > 0) {
      const sugBox = document.createElement("div");
      sugBox.className = "suggestions-box";
      for (const q of meta.suggestions) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "chip-btn";
        btn.textContent = q;
        btn.addEventListener("click", () => sendQuestion(q));
        sugBox.appendChild(btn);
      }
      bubble.appendChild(sugBox);
    }
  }

  row.appendChild(avatar);
  row.appendChild(bubble);
  chatWindow.appendChild(row);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

async function sendQuestion(question) {
  const trimmed = question.trim();
  if (!trimmed) return;

  appendMessage("user", trimmed);
  userInput.value = "";
  sendBtn.disabled = true;

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: trimmed }),
    });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.error || "Failed to get response.");
    }
    appendMessage("bot", data.answer, data);
  } catch (err) {
    appendMessage("bot", `Error: ${err.message}`);
  } finally {
    sendBtn.disabled = false;
    userInput.focus();
  }
}

async function loadInitialFAQs() {
  try {
    const res = await fetch("/api/faqs");
    const data = await res.json();
    nlpBadgeEl.textContent = `NLP Engine: ${data.nlp_backend || "TF-IDF"}`;

    const sampleQuestions = (data.faqs || []).slice(0, 4);
    promptChipsEl.innerHTML = "";
    for (const faq of sampleQuestions) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chip-btn";
      btn.textContent = faq.question;
      btn.addEventListener("click", () => sendQuestion(faq.question));
      promptChipsEl.appendChild(btn);
    }
  } catch {
    nlpBadgeEl.textContent = "NLP Engine: Ready";
  }
}

chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  sendQuestion(userInput.value);
});

loadInitialFAQs();
