import client from './client';

export interface ToolCallRecord {
  function_name: string;
  arguments: Record<string, any>;
  result: Record<string, any>;
  duration_ms: number;
}

export interface CalendarEvent {
  event_id: string;
  title: string;
  date: string;
  start_time: string;
  end_time: string;
  duration_minutes: number;
  timezone: string;
  description?: string;
  html_link?: string;
  color?: string;
}

export interface Slot {
  date: string;
  start_time: string;
  end_time: string;
  timezone: string;
  duration_minutes: number;
}

export interface ChatRequest {
  session_id: string;
  message: string;
  timezone: string;
  context_window?: number;
}

export interface ChatResponse {
  response: string;
  session_id: string;
  tool_calls: ToolCallRecord[];
  events_affected: CalendarEvent[];
  suggested_slots: Slot[] | null;
  any_tool_used: boolean;  // FIX 7
  error: string | null;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'tool';
  content: string;
  tool_calls?: ToolCallRecord[];
  timestamp: Date;
}

export async function sendMessage(payload: ChatRequest): Promise<ChatResponse> {
  const { data } = await client.post<ChatResponse>('/api/chat', payload);
  return data;
}

export async function getChatHistory(sessionId: string) {
  const { data } = await client.get(`/api/chat/history/${sessionId}`);
  return data;
}

export async function clearChatHistory(sessionId: string) {
  const { data } = await client.delete(`/api/chat/history/${sessionId}`);
  return data;
}

export async function listSessions() {
  const { data } = await client.get('/api/chat/sessions');
  return data;
}
