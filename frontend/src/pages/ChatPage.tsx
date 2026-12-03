import { MessageSquare, Plus, Store } from "lucide-react";
import toast from "react-hot-toast";

import { useConversation } from "../hooks/useConversation";
import MessageList from "../components/common/MessageList";
import ChatInput from "../components/common/ChatInput";

function ChatPage() {
  const { sessionId, messages, isLoading, sendUserMessage, clearConversation } =
    useConversation();

  const handleSendMessage = async (message: string) => {
    try {
      await sendUserMessage(message);
    } catch (error) {
      console.error("Failed to send message:", error);
      toast.error("Unable to send message. Please try again.");
    }
  };

  const handleNewConversation = () => {
    clearConversation();
    toast.success("New conversation started.");
  };

  return (
    <div className="flex h-screen flex-col bg-slate-100">
      {/* Header */}
      <header className="flex items-center justify-between border-b border-slate-200 bg-white px-6 py-4 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-600 text-white">
            <Store size={22} />
          </div>

          <div>
            <h1 className="text-lg font-bold text-slate-900">Lenden Voice</h1>
            <p className="text-xs text-slate-500">Speak. Transact. Done.</p>
          </div>
        </div>

        <button
          type="button"
          onClick={handleNewConversation}
          className="flex items-center gap-2 rounded-lg border border-slate-300 px-3 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-100"
        >
          <Plus size={17} />
          New Chat
        </button>
      </header>

      {/* Conversation area */}
      <main className="mx-auto flex w-full max-w-5xl flex-1 flex-col overflow-hidden bg-white shadow-sm">
        <div className="flex items-center gap-2 border-b border-slate-100 px-5 py-3">
          <MessageSquare size={17} className="text-blue-600" />

          <span className="text-sm font-semibold text-slate-700">
            Business Assistant
          </span>

          <span className="ml-auto text-xs text-slate-400">
            {sessionId ? "Conversation active" : "New conversation"}
          </span>
        </div>

        <MessageList messages={messages} isLoading={isLoading} />

        <ChatInput onSend={handleSendMessage} disabled={isLoading} />
      </main>
    </div>
  );
}

export default ChatPage;
