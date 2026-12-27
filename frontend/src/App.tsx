import { useState } from "react";
import { ChatMode } from "./components/ChatMode";
import { DropdownMode } from "./components/DropdownMode";
import { MenuIcon } from "./components/icons";
import { ModeSwitch } from "./components/ModeSwitch";
import { Sidebar } from "./components/Sidebar";
import { ThemeToggle } from "./components/ThemeToggle";
import { useChats } from "./hooks/useChats";
import { useTheme } from "./hooks/useTheme";
import type { Mode } from "./types";

function App() {
  const { history, activeChat, isWaiting, submit, selectChat, startNewChat } = useChats();
  const { isDark, toggleTheme } = useTheme();
  const [mode, setMode] = useState<Mode>("chat");
  const [isSidebarOpen, setSidebarOpen] = useState(false);

  // Picking from the history always returns to the chat view.
  function openChat(id: string | null) {
    if (id) selectChat(id);
    else startNewChat();
    setMode("chat");
    setSidebarOpen(false);
  }

  return (
    <div className="flex h-dvh overflow-hidden">
      <Sidebar
        history={history}
        activeId={activeChat?.id ?? null}
        isOpen={isSidebarOpen}
        onSelect={openChat}
        onNew={() => openChat(null)}
        onClose={() => setSidebarOpen(false)}
      />

      <main className="flex min-w-0 flex-1 flex-col">
        <header className="grid grid-cols-[1fr_auto_1fr] items-center gap-2 px-4 py-3">
          <button
            type="button"
            aria-label="Open history"
            onClick={() => setSidebarOpen(true)}
            className="justify-self-start rounded-lg p-2 text-muted hover:text-ink md:invisible"
          >
            <MenuIcon className="size-5" />
          </button>
          <ModeSwitch mode={mode} onChange={setMode} />
          <div className="justify-self-end">
            <ThemeToggle isDark={isDark} onToggle={toggleTheme} />
          </div>
        </header>

        {mode === "chat" ? (
          <ChatMode chat={activeChat} isWaiting={isWaiting} onSubmit={submit} />
        ) : (
          <DropdownMode />
        )}
      </main>
    </div>
  );
}

export default App;
