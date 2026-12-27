import type { Chat } from "../types";
import { Composer } from "./Composer";
import { EmptyState } from "./EmptyState";
import { MessageList } from "./MessageList";

interface Props {
  chat: Chat | null;
  isWaiting: boolean;
  onSubmit: (question: string) => void;
}

export function ChatMode({ chat, isWaiting, onSubmit }: Props) {
  return (
    <>
      <div className="flex-1 overflow-y-auto">
        {chat ? <MessageList turns={chat.turns} /> : <EmptyState onPick={onSubmit} />}
      </div>
      {/* The key clears any half-typed text when another chat is opened. */}
      <Composer key={chat?.id ?? "new"} disabled={isWaiting} onSubmit={onSubmit} />
    </>
  );
}
