const form = document.querySelector("#chat-form");
const input = document.querySelector("#message");
const conversation = document.querySelector("#conversation");
const voiceButton = document.querySelector("#voice-button");
const voiceLabel = document.querySelector("#voice-label");
const voiceOutputButton = document.querySelector("#voice-output-button");
const assistantState = document.querySelector("#assistant-state");
const assistantHint = document.querySelector("#assistant-hint");
const voiceNote = document.querySelector("#voice-note");
const coreWrap = document.querySelector("#core-wrap");

let voiceOutputEnabled = true;

function addBubble(text, kind) {
  const bubble = document.createElement("div");
  bubble.className = "bubble " + kind;
  bubble.textContent = text;
  conversation.appendChild(bubble);
  bubble.scrollIntoView({ behavior: "smooth", block: "end" });
}

function speakReply(text) {
  if (!voiceOutputEnabled || !("speechSynthesis" in window)) return;
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.rate = 1;
  utterance.pitch = 1;
  utterance.onstart = () => {
    assistantState.textContent = "Speaking...";
    assistantHint.textContent = "Violet is replying aloud.";
  };
  utterance.onend = () => {
    assistantState.textContent = "I'm here when you need me.";
    assistantHint.textContent = "Your personal assistant, ready to listen.";
  };
  window.speechSynthesis.speak(utterance);
}

async function sendMessage(message) {
  if (!message.trim()) return;
  addBubble(message, "user");
  assistantState.textContent = "Thinking...";
  assistantHint.textContent = "Preparing a response.";
  coreWrap.classList.add("working");
  const button = form.querySelector("button");
  button.disabled = true;

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: message.trim() })
    });
    if (!response.ok) throw new Error("Server returned " + response.status);
    const data = await response.json();
    addBubble(data.reply, "violet");
    assistantState.textContent = "I'm here when you need me.";
    assistantHint.textContent = "The interface is connected. AI model setup is still pending.";
    speakReply(data.reply);
  } catch (error) {
    addBubble("I couldn't reach the Violet backend. Check that the server is running.", "violet");
    assistantState.textContent = "Connection interrupted.";
    assistantHint.textContent = "Please check the local backend.";
  } finally {
    coreWrap.classList.remove("working");
    button.disabled = false;
    input.focus();
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;
  input.value = "";
  await sendMessage(message);
});

voiceOutputButton.addEventListener("click", () => {
  voiceOutputEnabled = !voiceOutputEnabled;
  voiceOutputButton.setAttribute("aria-pressed", String(voiceOutputEnabled));
  voiceOutputButton.textContent = voiceOutputEnabled ? "VOICE REPLIES ON" : "VOICE REPLIES OFF";
  if (!voiceOutputEnabled && "speechSynthesis" in window) window.speechSynthesis.cancel();
});

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
let recognition = null;
let listening = false;

if (SpeechRecognition) {
  recognition = new SpeechRecognition();
  recognition.lang = navigator.language || "en-US";
  recognition.continuous = false;
  recognition.interimResults = true;

  recognition.onstart = () => {
    listening = true;
    voiceButton.classList.add("listening");
    voiceLabel.textContent = "LISTENING...";
    assistantState.textContent = "I'm listening.";
    assistantHint.textContent = "Speak naturally. I'll capture your words.";
  };

  recognition.onresult = (event) => {
    let transcript = "";
    for (let i = event.resultIndex; i < event.results.length; i++) {
      transcript += event.results[i][0].transcript;
    }
    input.value = transcript;
    if (event.results[event.results.length - 1].isFinal) {
      recognition.stop();
      sendMessage(transcript);
      input.value = "";
    }
  };

  recognition.onerror = (event) => {
    assistantState.textContent = "Voice input unavailable.";
    assistantHint.textContent = "Try typing, or check microphone permission.";
    voiceNote.textContent = "Speech recognition message: " + event.error;
  };

  recognition.onend = () => {
    listening = false;
    voiceButton.classList.remove("listening");
    voiceLabel.textContent = "START SPEAKING";
  };
} else {
  voiceButton.disabled = true;
  voiceLabel.textContent = "VOICE NOT SUPPORTED";
  voiceNote.textContent = "This browser does not support speech recognition. You can still type messages.";
}

voiceButton.addEventListener("click", () => {
  if (!recognition) return;
  if (listening) recognition.stop();
  else {
    try {
      recognition.start();
    } catch (error) {
      voiceNote.textContent = "Voice input could not start. Check microphone permission and try again.";
    }
  }
});
