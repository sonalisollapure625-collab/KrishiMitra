const chatMessages = document.getElementById("chatMessages");
const userMessage = document.getElementById("userMessage");
const sendButton = document.getElementById("sendButton");
const languageSelect = document.getElementById("language");

function addMessage(message, type) {
    const messageDiv = document.createElement("div");

    messageDiv.className = `message ${type}-message`;
    messageDiv.textContent = message;

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return messageDiv;
}

async function sendMessage() {
    const message = userMessage.value.trim();

    if (!message) {
        return;
    }

    addMessage(message, "user");
    userMessage.value = "";

    sendButton.disabled = true;

    const loadingMessage = addMessage(
        "KrishiMitra is thinking... 🌱",
        "bot"
    );

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message,
                language: languageSelect.value
            })
        });

        const data = await response.json();

        loadingMessage.remove();

        if (!response.ok) {
            addMessage(data.error || "Something went wrong.", "bot");
            return;
        }

        addMessage(data.reply, "bot");

    } catch (error) {
        loadingMessage.remove();

        addMessage(
            "Unable to connect to KrishiMitra. Please try again.",
            "bot"
        );

        console.error("Chat error:", error);

    } finally {
        sendButton.disabled = false;
        userMessage.focus();
    }
}

sendButton.addEventListener("click", sendMessage);

userMessage.addEventListener("keydown", function(event) {
    if (event.key === "Enter") {
        sendMessage();
    }
});
