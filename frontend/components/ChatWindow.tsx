"use client";

import { FormEvent, useState } from "react";
import { ChatEvent, askQuestion } from "@/lib/api";

type Message = {
  role: "user" | "assistant";
  text: string;
  pages?: number[];
};

const NOT_FOUND = "I couldn't find that in the document.";

function applyEvent(message: Message, event: ChatEvent): Message {
  if (event.type === "token") return { ...message, text: message.text + event.value };
  if (event.type === "sources") return { ...message, pages: event.value };
  return { ...message, text: event.value };
}

export default function ChatWindow({ documentId }: { documentId: string }) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState(false);

  function updateAnswer(update: (message: Message) => Message) {
    setMessages((current) => [...current.slice(0, -1), update(current[current.length - 1])]);
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    const text = question.trim();
    if (!text || busy) return;

    setQuestion("");
    setBusy(true);
    setMessages((current) => [...current, { role: "user", text }, { role: "assistant", text: "" }]);

    try {
      await askQuestion(documentId, text, (chatEvent) =>
        updateAnswer((message) => applyEvent(message, chatEvent)),
      );
    } catch (error) {
      const reason = error instanceof Error ? error.message : "Something went wrong";
      updateAnswer((message) => ({ ...message, text: reason }));
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="card">
      <div className="messages">
        {messages.map((message, index) => (
          <div key={index} className={`message ${message.role}`}>
            <p>{message.text || "..."}</p>
            {message.pages && !message.text.startsWith(NOT_FOUND) && (
              <small>Retrieved from page {message.pages.join(", ")}</small>
            )}
          </div>
        ))}
      </div>

      <form onSubmit={handleSubmit}>
        <input
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Ask about the document"
        />
        <button disabled={busy}>Send</button>
      </form>
    </section>
  );
}
