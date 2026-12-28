import type { Chat } from "../types";
import { PlusIcon } from "./icons";

interface Props {
  history: Chat[];
  activeId: string | null;
  isOpen: boolean;
  onSelect: (id: string) => void;
  onNew: () => void;
  onClose: () => void;
}

export function Sidebar({ history, activeId, isOpen, onSelect, onNew, onClose }: Props) {
  return (
    <>
      {isOpen && (
        <button
          type="button"
          aria-label="Close history"
          className="fixed inset-0 z-10 bg-black/30 md:hidden"
          onClick={onClose}
        />
      )}
      <aside
        className={`fixed inset-y-0 left-0 z-20 flex w-64 flex-col border-r border-line bg-sunken transition-transform md:static md:visible md:translate-x-0 ${
          isOpen ? "translate-x-0" : "invisible -translate-x-full"
        }`}
      >
        <div className="flex items-center gap-2 px-4 py-4">
          <span className="size-2.5 rounded-full bg-accent" />
          <span className="text-sm font-semibold tracking-tight">Mini Clinical Data Platform</span>
        </div>

        <div className="px-3">
          <button
            type="button"
            onClick={onNew}
            className="flex w-full items-center gap-2 rounded-lg border border-line bg-surface px-3 py-2 text-sm font-medium transition-colors hover:border-accent hover:text-accent"
          >
            <PlusIcon />
            New query
          </button>
        </div>

        <nav aria-label="History" className="mt-5 flex-1 overflow-y-auto px-3 pb-4">
          <h2 className="px-2 pb-2 text-xs font-medium text-muted">History</h2>
          {history.length === 0 ? (
            <p className="px-2 text-sm text-muted">Your questions will appear here.</p>
          ) : (
            <ul className="space-y-0.5">
              {history.map((chat) => (
                <li key={chat.id}>
                  <button
                    type="button"
                    title={chat.title}
                    aria-current={chat.id === activeId}
                    onClick={() => onSelect(chat.id)}
                    className={`w-full truncate rounded-lg px-2 py-2 text-left text-sm transition-colors ${
                      chat.id === activeId ? "bg-accent-soft text-ink" : "text-muted hover:bg-surface hover:text-ink"
                    }`}
                  >
                    {chat.title}
                  </button>
                </li>
              ))}
            </ul>
          )}
        </nav>
      </aside>
    </>
  );
}
