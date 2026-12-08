import { useCallback, useEffect, useRef, useState, type UIEvent } from "react";
import { prefersReducedMotion } from "@/lib/motion";

const NEAR_BOTTOM_PX = 80;

export function useChatScroll(messageCount: number, thinking: boolean) {
  const endRef = useRef<HTMLDivElement>(null);
  const stick = useRef(true);
  const firstScroll = useRef(true);
  const [showJump, setShowJump] = useState(false);

  const scrollToEnd = useCallback((smooth: boolean) => {
    endRef.current?.scrollIntoView({
      behavior: smooth && !prefersReducedMotion() ? "smooth" : "auto",
      block: "end",
    });
  }, []);

  useEffect(() => {
    if (!stick.current) return;
    scrollToEnd(!firstScroll.current);
    firstScroll.current = false;
  }, [messageCount, thinking, scrollToEnd]);

  const onScroll = (event: UIEvent<HTMLDivElement>) => {
    const element = event.currentTarget;
    const nearBottom = element.scrollHeight - element.scrollTop - element.clientHeight < NEAR_BOTTOM_PX;
    stick.current = nearBottom;
    setShowJump(!nearBottom);
  };

  const follow = () => {
    stick.current = true;
    setShowJump(false);
  };

  const jumpToLatest = () => {
    follow();
    scrollToEnd(true);
  };

  const reset = () => {
    follow();
    firstScroll.current = true;
  };

  return { endRef, showJump, onScroll, follow, jumpToLatest, reset };
}
