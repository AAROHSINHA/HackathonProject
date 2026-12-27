import { useState } from "react";
import { ask } from "../api/ask";
import type { Answer, Chat } from "../types";

/** Query history, kept in memory and keyed by chat id. */
export function useChats() {
  const [chats, setChats] = useState<Record<string, Chat>>({});
  // Null means a new query that has not been asked yet.
  const [activeId, setActiveId] = useState<string | null>(null);

  const activeChat = activeId ? chats[activeId] : null;
  const isWaiting = activeChat?.turns.some((turn) => !turn.answer) ?? false;

  function setAnswer(chatId: string, turnId: string, answer: Answer) {
    setChats((current) => {
      const chat = current[chatId];
      const turns = chat.turns.map((turn) =>
        turn.id === turnId ? { ...turn, answer } : turn,
      );
      return { ...current, [chatId]: { ...chat, turns } };
    });
  }

  async function submit(question: string) {
    const chatId = activeId ?? crypto.randomUUID();
    const turnId = crypto.randomUUID();

    setChats((current) => {
      const chat = current[chatId] ?? { id: chatId, title: question, turns: [] };
      const turns = [...chat.turns, { id: turnId, question, answer: null }];
      return { ...current, [chatId]: { ...chat, turns } };
    });
    setActiveId(chatId);

    try {
      setAnswer(chatId, turnId, await ask(question));
    } catch {
      setAnswer(chatId, turnId, {
        type: "message",
        text: "Something went wrong. Please try again.",
      });
    }
  }

  return {
    // Newest first.
    history: Object.values(chats).reverse(),
    activeChat,
    isWaiting,
    submit,
    selectChat: setActiveId,
    startNewChat: () => setActiveId(null),
  };
}
