import { useState } from "react";
import { sendMessage } from "../services/conversationService";
import type { ChatMessage, ConversationState } from "../types/conversation";

export const useConversation = () => {
  const [state, setState] = useState<ConversationState>({
    sessionId: null,
    messages: [],
    isLoading: false,
  });

  const sendUserMessage = async (content: string) => {
    const message = content.trim();

    if (!message || state.isLoading) return;

    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: message,
      timestamp: new Date(),
    };

    setState((previous) => ({
      ...previous,
      messages: [...previous.messages, userMessage],
      isLoading: true,
    }));

    try {
      const response = await sendMessage(message, state.sessionId ?? undefined);

      const assistantMessage: ChatMessage = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: response.assistant_response,
        timestamp: new Date(),
      };

      setState((previous) => ({
        ...previous,
        sessionId: response.session_id,
        messages: [...previous.messages, assistantMessage],
        isLoading: false,
      }));
    } catch (error) {
      setState((previous) => ({
        ...previous,
        messages: previous.messages.filter(
          (item) => item.id !== userMessage.id,
        ),
        isLoading: false,
      }));

      throw error;
    }
  };

  const clearConversation = () => {
    setState({
      sessionId: null,
      messages: [],
      isLoading: false,
    });
  };

  return {
    ...state,
    sendUserMessage,
    clearConversation,
  };
};
