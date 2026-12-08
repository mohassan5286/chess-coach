import { useLayoutEffect, type KeyboardEvent, type RefObject } from "react";
import Icon from "@/components/ui/Icon";

interface Props {
  value: string;
  canSend: boolean;
  showJump: boolean;
  inputRef: RefObject<HTMLTextAreaElement>;
  onChange: (value: string) => void;
  onSubmit: () => void;
  onJump: () => void;
}

const MAX_LENGTH = 1000;
const COUNTER_FROM = 800;
const MAX_INPUT_PX = 168;

export default function Composer({ value, canSend, showJump, inputRef, onChange, onSubmit, onJump }: Props) {
  useLayoutEffect(() => {
    const element = inputRef.current;
    if (!element) return;
    element.style.height = "auto";
    element.style.height = `${Math.min(element.scrollHeight, MAX_INPUT_PX)}px`;
  }, [value, inputRef]);

  const onKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
      event.preventDefault();
      onSubmit();
    }
  };

  return (
    <form
      className="cb-composer"
      onSubmit={(event) => {
        event.preventDefault();
        onSubmit();
      }}
    >
      {showJump ? (
        <button type="button" className="cb-jump" onClick={onJump}>
          Jump to latest
        </button>
      ) : null}

      <div className="cb-col">
        <div className="cb-box">
          <textarea
            ref={inputRef}
            rows={1}
            value={value}
            maxLength={MAX_LENGTH}
            placeholder="Ask Coach"
            aria-label="Your question"
            aria-describedby="cb-hint"
            enterKeyHint="send"
            onChange={(event) => onChange(event.target.value)}
            onKeyDown={onKeyDown}
          />

          <button type="submit" className="cb-send" aria-label="Send message" disabled={!canSend}>
            <Icon name="arrowUp" size={18} />
          </button>
        </div>

        <p className="cb-hint" id="cb-hint">
          {value.length >= COUNTER_FROM ? (
            <span className="cb-count" aria-live="polite">
              {value.length}/{MAX_LENGTH}
            </span>
          ) : null}
        </p>
      </div>
    </form>
  );
}
