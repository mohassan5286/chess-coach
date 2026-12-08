import { memo } from "react";
import type { Message } from "./types";

interface Props {
  role: Message["role"];
  text: string;
  failed?: boolean;
  onRetry?: () => void;
}

function ChatMessage({ role, text, failed = false, onRetry }: Props) {
  return (
    <article className={`cb-msg cb-${role}`} data-failed={failed || undefined}>
      {role === "coach" ? <span className="cb-who">Coach</span> : <span className="cb-sr">You said: </span>}

      <p className="cb-text">{text}</p>

      {failed && onRetry ? (
        <button type="button" className="cb-retry" onClick={onRetry}>
          Try again
        </button>
      ) : null}
    </article>
  );
}

export default memo(ChatMessage);
