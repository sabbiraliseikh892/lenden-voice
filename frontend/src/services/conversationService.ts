import axios from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/v1";

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
    Accept: "application/json",
  },
});

export interface ConversationRequest {
  message: string;
  session_id?: string;
}

export interface ConversationResponse {
  session_id: string;
  user_message: string;
  assistant_response: string;
}

export const sendMessage = async (
  message: string,
  sessionId?: string,
): Promise<ConversationResponse> => {
  const response = await api.post<ConversationResponse>("/conversation", {
    message,
    session_id: sessionId,
  } satisfies ConversationRequest);

  return response.data;
};

export default api;
