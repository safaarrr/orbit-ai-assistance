const form = document.querySelector("#chat-form");
const input = document.querySelector("#message");
const conversation = document.querySelector("#conversation");
const voiceButton = document.querySelector("#voice-button");
const voiceLabel = document.querySelector("#voice-label");
const voiceOutputButton = document.querySelector("#voice-output-button");
const voicePicker = document.querySelector("#voice-picker");
const assistantState = document.querySelector("#assistant-state");
const assistantHint = document.querySelector("#assistant-hint");
const voiceNote = document.querySelector("#voice-note");
const coreWrap = document.querySelector("#core-wrap");

let voiceOutputEnabled = true;
const conversationHistory = [];
let availableVoices = [];
let selectedVoice = null;

function addBubble(text, kind) {
  const bubble = document.createElement("div");
  bubble.className = "bubble " + kind;
  bubble.textContent = text;
  conversation.appendChild(bubble);
  bubble.scrollIntoView({ behavior: "smooth", block: "end" });
}

function preferredFemaleVoice(voices) {
  const femaleHints = ["female", "zira", "samantha", "jenny", "aria", "sonia", "hazel", "sara", "karen", "moira", "tessa", " victoria", "google uk english female"];
  const english = voices.filter((voice) => /^en(-|_)/i.test(voice.lang));
  const pool = english.length ? english : voices;
  return pool.find((voice) => femaleHints.some((hint) => voice.name.toLowerCase().includes(hint.trim()))) || pool.find((voice) => /natural|online/i.test(voice.name)) || pool[0] || null;
}

function loadVoices() {
  if (!("speechSynthesis" in window)) {
    voiceNote.textContent = "Spoken replies are not supported by this browser.";
    return;
  }
  availableVoices = window.speechSynthesis.getVoices();
  if (!availableVoices.length) return;
  const previous = voicePicker.value;
  voicePicker.replaceChildren();
  availableVoices.forEach((voice, index) => {
    const option = document.createElement("option");
    option.value = String(index);
    option.textContent = voice.name + " (" + voice.lang + ")";
    voicePicker.appendChild(option);
  });
  const preferred = preferredFemaleVoice(availableVoices);
  const preferredIndex = preferred ? availableVoices.indexOf(preferred) : 0;
  const previousVoice = previous !== "" ? availableVoices[Number(previous)] : null;
  const previousIndex = previousVoice ? availableVoices.indexOf(previousVoice) : -1;
  selectedVoice = previousIndex >= 0 ? previousVoice : preferred;
  voicePicker.value = String(previousIndex >= 0 ? previousIndex : preferredIndex);
  if (selectedVoice) voiceNote.textContent = "Speaking voice: " + selectedVoice.name + ". You can change it above.";
}

function speakReply(text) {
  if (!voiceOutputEnabled || !("speechSynthesis" in window)) return;
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  if (selectedVoice) utterance.voice = selectedVoice;
  utterance.rate = 0.96;
  utterance.pitch = 1.08;
  utterance.onstart = () => {
    assistantState.textContent = "Speaking...";
    assistantHint.textContent = "Violet is replying aloud.";
  };
  utterance.onend = () => {
    assistantState.textContent = "I'm here when you need me.";
    assistantHint.textContent = "Your personal assistant, ready to listen.";
  };
  utterance.onerror = () => {
    voiceNote.textContent = "The selected voice could not play. Try another voice from the voice list.";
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
      body: JSON.stringify({ message: message.trim(), history: conversationHistory.slice(-20) })
    });
    if (!response.ok) {
      const problem = await response.json().catch(() => ({}));
      throw new Error(problem.detail || ("Server returned " + response.status));
    }
    const data = await response.json();
    conversationHistory.push({ role: "user", content: message.trim() });
    conversationHistory.push({ role: "assistant", content: data.reply });
    addBubble(data.reply, "violet");
    assistantState.textContent = "I'm here when you need me.";
    assistantHint.textContent = "The interface is connected. AI model setup is still pending.";
    speakReply(data.reply);
  } catch (error) {
    addBubble(error.message || "I couldn't reach the Violet backend. Check that the server is running.", "violet");
    assistantState.textContent = "Connection interrupted.";
    assistantHint.textContent = "Check the message in the conversation for the next step.";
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

voicePicker.addEventListener("change", () => {
  selectedVoice = availableVoices[Number(voicePicker.value)] || null;
  if (selectedVoice) voiceNote.textContent = "Speaking voice: " + selectedVoice.name + ".";
});

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
let recognition = null;
let listening = false;

if (SpeechRecognition) {
  recognition = new SpeechRecognition();
  recognition.lang = navigator.language || "en-IN";
  recognition.continuous = false;
  recognition.interimResults = true;

  recognition.onstart = () => {
    listening = true;
    voiceButton.classList.add("listening");
    voiceLabel.textContent = "LISTENING...";
    assistantState.textContent = "I'm listening.";
    assistantHint.textContent = "Speak naturally. I'll capture your words.";
    voiceNote.textContent = "Microphone is active. Speak now.";
  };

  recognition.onresult = (event) => {
    let transcript = "";
    for (let i = 0; i < event.results.length; i++) transcript += event.results[i][0].transcript;
    input.value = transcript;
    if (event.results[event.results.length - 1].isFinal) {
      recognition.stop();
      input.value = "";
      sendMessage(transcript);
    }
  };

  recognition.onerror = (event) => {
    const messages = {
      "not-allowed": "Microphone permission is blocked. Allow microphone access for localhost in your browser settings.",
      "service-not-allowed": "The browser speech service is unavailable. Try Google Chrome and check its microphone permission.",
      "no-speech": "I didn't hear speech. Press Start Speaking and try again.",
      "audio-capture": "No microphone was detected. Connect or enable a microphone.",
      "network": "The browser speech recognition service needs a network connection."
    };
    voiceNote.textContent = messages[event.error] || ("Voice input error: " + event.error);
    assistantState.textContent = "Voice input unavailable.";
    assistantHint.textContent = "Check the message below the microphone button.";
  };

  recognition.onend = () => {
    listening = false;
    voiceButton.classList.remove("listening");
    voiceLabel.textContent = "START SPEAKING";
  };
} else {
  voiceButton.disabled = true;
  voiceLabel.textContent = "VOICE NOT SUPPORTED";
  voiceNote.textContent = "Speech recognition is not available in this browser. Try the latest Google Chrome.";
}

voiceButton.addEventListener("click", () => {
  if (!recognition) {
    voiceNote.textContent = "This browser does not expose speech recognition. Open Violet in Google Chrome.";
    return;
  }
  if (listening) {
    recognition.stop();
    return;
  }
  try {
    recognition.start();
  } catch (error) {
    voiceNote.textContent = "Microphone could not start. If it is already listening, wait a moment and try again.";
  }
});

if ("speechSynthesis" in window) {
  loadVoices();
  window.speechSynthesis.onvoiceschanged = loadVoices;
} else {
  voicePicker.disabled = true;
  voiceNote.textContent = "This browser does not support spoken replies.";
}
