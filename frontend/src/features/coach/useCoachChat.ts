import { useEffect, useRef, useState } from "react";
import { api } from "@/api/client";
import { ApiError } from "@/api/http";
import { chatStorageKey, createId, loadChat, saveChat } from "./chatStorage";
import type { Message } from "./types";

function failureText(error: unknown) {
  const status = error instanceof ApiError ? error.httpStatus : 0;
  if (status === 504) return "That took too long. Try a shorter question.";
  if (status === 503) return "The coach is offline right now. Try again soon.";
  return "Something went wrong. Try again.";
}

export function useCoachChat(username: string) {
  const storageKey = chatStorageKey(username);
  const [messages, setMessages] = useState<Message[]>(() => loadChat(storageKey));
  const [thinking, setThinking] = useState(false);
  const epoch = useRef(0);

  useEffect(() => saveChat(storageKey, messages), [messages, storageKey]);

  const append = (message: Omit<Message, "id">) =>
    setMessages((all) => [...all, { id: createId(), ...message }]);

  const ask = async (question: string, addUser = true) => {
    if (thinking) return;
    const run = epoch.current;
    setThinking(true);
    if (addUser) append({ role: "user", text: question });

    try {
      const { answer } = await api.coach(question);
      if (run === epoch.current) append({ role: "coach", text: answer });
    } catch (error) {
      if (run === epoch.current) {
        append({ role: "coach", text: failureText(error), failed: true, question });
      }
    } finally {
      if (run === epoch.current) setThinking(false);
    }
  };

  const retry = (message: Message) => {
    if (thinking || !message.question) return;
    setMessages((all) => all.filter((item) => item.id !== message.id));
    void ask(message.question, false);
  };

  const reset = () => {
    epoch.current += 1;
    setMessages([]);
    setThinking(false);
  };

  return { messages, thinking, ask, retry, reset };
}
