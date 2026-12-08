import { safeStorage } from "@/lib/storage";
import type { Message } from "./types";

export const chatStorageKey = (username: string) => `coach-chat:${username}`;

export const createId = () =>
  typeof crypto !== "undefined" && "randomUUID" in crypto
    ? crypto.randomUUID()
    : `${Date.now()}-${Math.random().toString(36).slice(2)}`;

const isMessage = (value: unknown): value is Message => {
  const message = value as Partial<Message> | null;
  return (
    typeof message?.id === "string" &&
    (message.role === "user" || message.role === "coach") &&
    typeof message.text === "string"
  );
};

export function loadChat(key: string): Message[] {
  const raw = safeStorage.get(sessionStorage, key);
  if (!raw) return [];
  try {
    const data: unknown = JSON.parse(raw);
    return Array.isArray(data) ? data.filter(isMessage) : [];
  } catch {
    return [];
  }
}

export function saveChat(key: string, messages: Message[]) {
  if (messages.length) safeStorage.set(sessionStorage, key, JSON.stringify(messages));
  else safeStorage.remove(sessionStorage, key);
}
