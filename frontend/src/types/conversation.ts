export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: Date;
}

export interface ConversationState {
  sessionId: string | null;
  messages: ChatMessage[];
  isLoading: boolean;
}
