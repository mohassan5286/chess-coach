import { useRef, type KeyboardEvent } from "react";

export interface Segment<T extends string> {
  value: T;
  label: string;
  count?: number;
}

interface Props<T extends string> {
  label: string;
  value: T;
  options: Segment<T>[];
  onChange: (value: T) => void;
  kind?: "tabs" | "choice";
  arrowKeys?: boolean;
}

const ARROW_STEP: Record<string, number> = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 };

export default function SegmentedControl<T extends string>({
  label,
  value,
  options,
  onChange,
  kind = "choice",
  arrowKeys = true,
}: Props<T>) {
  const root = useRef<HTMLDivElement>(null);
  const isTabs = kind === "tabs";

  const onKeyDown = (event: KeyboardEvent) => {
    const step = ARROW_STEP[event.key];
    if (!step) return;
    event.preventDefault();
    const current = options.findIndex((option) => option.value === value);
    const nextIndex = (current + step + options.length) % options.length;
    onChange(options[nextIndex].value);
    requestAnimationFrame(() => root.current?.querySelectorAll<HTMLElement>("button")[nextIndex]?.focus());
  };

  return (
    <div
      className="seg"
      ref={root}
      role={isTabs ? "tablist" : "radiogroup"}
      aria-label={label}
      onKeyDown={arrowKeys ? onKeyDown : undefined}
    >
      {options.map((option) => {
        const selected = option.value === value;
        return (
          <button
            key={option.value}
            type="button"
            role={isTabs ? "tab" : "radio"}
            aria-selected={isTabs ? selected : undefined}
            aria-checked={isTabs ? undefined : selected}
            tabIndex={selected || !arrowKeys ? 0 : -1}
            onClick={() => onChange(option.value)}
          >
            {option.label}
            {option.count != null && <span className="count">{option.count}</span>}
          </button>
        );
      })}
    </div>
  );
}
