const form = document.querySelector("#chat-form");
const input = document.querySelector("#message");
const conversation = document.querySelector("#conversation");

function addBubble(text, kind) {
  const bubble = document.createElement("div");
  bubble.className = "bubble " + kind;
  bubble.textContent = text;
  conversation.appendChild(bubble);
  bubble.scrollIntoView({ behavior: "smooth", block: "end" });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;

  addBubble(message, "user");
  input.value = "";
  const button = form.querySelector("button");
  button.disabled = true;

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message })
    });
    if (!response.ok) throw new Error("Server returned " + response.status);
    const data = await response.json();
    addBubble(data.reply, "orbit");
  } catch (error) {
    addBubble("I couldn't reach the Orbit backend. Check that the server is running.", "orbit");
  } finally {
    button.disabled = false;
    input.focus();
  }
});
