import { useEffect, useState } from "react";
import { prefersReducedMotion } from "@/lib/motion";
import ChatMessage from "./ChatMessage";
import type { Message } from "./types";

interface Props {
  message: Message;
  onRetry?: () => void;
}

const CHARACTERS_PER_TICK = 2;
const TICK_MS = 15;

export default function TypingMessage({ message, onRetry }: Props) {
  const [visibleText, setVisibleText] = useState("");

  useEffect(() => {
    if (prefersReducedMotion()) {
      setVisibleText(message.text);
      return;
    }

    let index = 0;
    let timeout: ReturnType<typeof setTimeout>;

    const typeNext = () => {
      index = Math.min(index + CHARACTERS_PER_TICK, message.text.length);
      setVisibleText(message.text.slice(0, index));
      if (index < message.text.length) timeout = setTimeout(typeNext, TICK_MS);
    };

    setVisibleText("");
    typeNext();
    return () => clearTimeout(timeout);
  }, [message.id, message.text]);

  return <ChatMessage role={message.role} text={visibleText} failed={message.failed} onRetry={onRetry} />;
}
