import { useRef, useState } from "react";
import Button from "@/components/ui/Button";
import { useAuth } from "@/features/auth/AuthProvider";
import ChatMessage from "./ChatMessage";
import CoachWelcome from "./CoachWelcome";
import Composer from "./Composer";
import TypingMessage from "./TypingMessage";
import { useChatScroll } from "./useChatScroll";
import { useCoachChat } from "./useCoachChat";
import "./coach.css";

export default function CoachPage() {
  const { user } = useAuth();
  const chat = useCoachChat(user?.username ?? "guest");
  const scroll = useChatScroll(chat.messages.length, chat.thinking);
  const [input, setInput] = useState("");
  const field = useRef<HTMLTextAreaElement>(null);

  const ask = (question: string) => {
    if (chat.thinking) return;
    scroll.follow();
    void chat.ask(question);
  };

  const submit = () => {
    const question = input.trim();
    if (!question || chat.thinking) return;
    setInput("");
    ask(question);
  };

  const askStarter = (question: string) => {
    ask(question);
    field.current?.focus();
  };

  const retry = (message: Parameters<typeof chat.retry>[0]) => {
    if (chat.thinking) return;
    scroll.follow();
    chat.retry(message);
  };

  const newChat = () => {
    if (chat.thinking) return;
    chat.reset();
    scroll.reset();
    setInput("");
    field.current?.focus();
  };

  const lastIndex = chat.messages.length - 1;

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Coach</h1>
        </div>
        <Button icon="plus" onClick={newChat} disabled={chat.thinking}>
          New chat
        </Button>
      </div>

      <section className="panel cb" aria-label="Conversation with the coach">
        <div className="cb-log" role="log" aria-busy={chat.thinking} onScroll={scroll.onScroll}>
          <div className="cb-col">
            {chat.messages.length === 0 ? (
              <CoachWelcome user={user} disabled={chat.thinking} onAsk={askStarter} />
            ) : (
              chat.messages.map((message, index) => {
                const onRetry = message.failed ? () => retry(message) : undefined;
                if (message.role === "coach" && index === lastIndex) {
                  return <TypingMessage key={message.id} message={message} onRetry={onRetry} />;
                }
                return (
                  <ChatMessage
                    key={message.id}
                    role={message.role}
                    text={message.text}
                    failed={message.failed}
                    onRetry={onRetry}
                  />
                );
              })
            )}

            {chat.thinking ? (
              <div className="cb-msg cb-coach" role="status">
                <span className="cb-who">Coach</span>
                <span className="cb-dots" aria-hidden="true">
                  <i />
                  <i />
                  <i />
                </span>
                <span className="cb-sr">Coach is thinking</span>
              </div>
            ) : null}

            <div ref={scroll.endRef} />
          </div>
        </div>

        <Composer
          value={input}
          canSend={input.trim().length > 0 && !chat.thinking}
          showJump={scroll.showJump}
          inputRef={field}
          onChange={setInput}
          onSubmit={submit}
          onJump={scroll.jumpToLatest}
        />
      </section>
    </>
  );
}
