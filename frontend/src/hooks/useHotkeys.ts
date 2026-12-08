import { useEffect, useRef } from "react";

const EDITABLE_TAGS = /^(INPUT|TEXTAREA|SELECT)$/;

export function useHotkeys(handlers: Record<string, () => void>) {
  const handlersRef = useRef(handlers);
  handlersRef.current = handlers;

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null;
      if (target && (target.isContentEditable || EDITABLE_TAGS.test(target.tagName))) return;
      if (event.defaultPrevented || event.metaKey || event.ctrlKey || event.altKey) return;
      const handler = handlersRef.current[event.key];
      if (handler) {
        event.preventDefault();
        handler();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);
}
