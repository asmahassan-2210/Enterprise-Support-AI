const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const chatBox = document.getElementById("chat-box");
const sendBtn = document.getElementById("send-btn");
const resetBtn = document.getElementById("reset-btn");
const exportBtn = document.getElementById("export-btn");
const sidebarExport = document.getElementById("sidebar-export");
const sidebarEscalate = document.getElementById("sidebar-escalate");
const errorBanner = document.getElementById("error-banner");
const latencyTag = document.getElementById("latency-tag");
const chips = document.querySelectorAll(".chip");

let sessionId = "session_" + Math.random().toString(36).substring(2, 11);

function getTime() {
  return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function showError(msg) {
  errorBanner.textContent = msg;
  errorBanner.classList.remove("hidden");
  setTimeout(() => errorBanner.classList.add("hidden"), 5000);
}

function appendMessage(text, sender, isTyping = false) {
  const msgDiv = document.createElement("div");
  msgDiv.classList.add("message", sender === "user" ? "user-message" : "bot-message");

  const avatar = document.createElement("div");
  avatar.classList.add("avatar", sender === "user" ? "user-avatar" : "bot-avatar");
  avatar.textContent = sender === "user" ? "YOU" : "AI";

  const content = document.createElement("div");
  content.classList.add("msg-content");

  const meta = document.createElement("div");
  meta.classList.add("msg-meta");
  meta.textContent = `${sender === "user" ? "You" : "Acme Assistant"} • ${getTime()}`;

  const bubble = document.createElement("div");
  bubble.classList.add("bubble");
  if (isTyping) bubble.classList.add("typing");
  bubble.textContent = text;

  content.appendChild(meta);
  content.appendChild(bubble);
  msgDiv.appendChild(avatar);
  msgDiv.appendChild(content);

  chatBox.appendChild(msgDiv);
  chatBox.scrollTop = chatBox.scrollHeight;
  return msgDiv;
}

async function sendMessage(text) {
  const message = text.trim();
  if (!message) {
    showError("Please enter a message before sending.");
    return;
  }

  errorBanner.classList.add("hidden");
  appendMessage(message, "user");
  userInput.value = "";
  userInput.disabled = true;
  sendBtn.disabled = true;
  latencyTag.textContent = "Thinking...";

  const startTime = performance.now();
  const typingIndicator = appendMessage("Analyzing request...", "bot", true);

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, message }),
    });

    const data = await response.json();
    const elapsed = Math.round(performance.now() - startTime);
    typingIndicator.remove();

    if (!response.ok) {
      latencyTag.textContent = "Error";
      showError(data.detail || "Failed to get a response.");
      return;
    }

    latencyTag.textContent = `${elapsed}ms`;
    appendMessage(data.reply, "bot");
  } catch (err) {
    typingIndicator.remove();
    latencyTag.textContent = "Offline";
    showError("Network error: Unable to reach the support server.");
  } finally {
    userInput.disabled = false;
    sendBtn.disabled = false;
    userInput.focus();
  }
}

chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  sendMessage(userInput.value);
});

chips.forEach((chip) => {
  chip.addEventListener("click", () => {
    sendMessage(chip.dataset.prompt);
  });
});

sidebarEscalate.addEventListener("click", () => {
  sendMessage("Please escalate this conversation to a human support specialist.");
});

function exportTranscript() {
  const messages = [...chatBox.querySelectorAll(".message")].map((el) => {
    const meta = el.querySelector(".msg-meta")?.textContent || "";
    const text = el.querySelector(".bubble")?.textContent.trim() || "";
    return `[${meta}]\n${text}\n`;
  });
  const blob = new Blob([messages.join("\n---\n\n")], { type: "text/plain" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `acme-support-${sessionId}.txt`;
  a.click();
  URL.revokeObjectURL(url);
}

exportBtn.addEventListener("click", exportTranscript);
sidebarExport.addEventListener("click", exportTranscript);

resetBtn.addEventListener("click", async () => {
  try {
    await fetch("/api/reset", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId }),
    });
  } catch (_) {}

  sessionId = "session_" + Math.random().toString(36).substring(2, 11);
  latencyTag.textContent = "Ready";
  chatBox.innerHTML = "";
  appendMessage("Session reset. How can I assist you today?", "bot");
});