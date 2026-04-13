import { useState, useRef, useEffect } from 'react';
import { AnimatePresence } from 'framer-motion';

import UserMessage from './UserMessage';
import AssistantMessage from './AssistantMessage';
import TypingIndicator from './TypingIndicator';
import InputBar from './InputBar';
import QuickActions from './QuickActions';
import { sendMessage, type ChatMessage } from '../../api/chat';

interface ChatPanelProps {
  sessionId: string;
  onEventsChanged?: () => void;
}

export default function ChatPanel({ sessionId, onEventsChanged }: ChatPanelProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [quickActionValue, setQuickActionValue] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  async function handleSend(text: string) {
    const timezone = Intl.DateTimeFormat().resolvedOptions().timeZone || 'Asia/Kolkata';

    // Add user message immediately (optimistic)
    const userMsg: ChatMessage = {
      id: crypto.randomUUID?.() || Date.now().toString(),
      role: 'user',
      content: text,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setIsLoading(true);
    setQuickActionValue('');

    try {
      const response = await sendMessage({
        session_id: sessionId,
        message: text,
        timezone,
      });

      const assistantMsg: ChatMessage = {
        id: crypto.randomUUID?.() || Date.now().toString(),
        role: 'assistant',
        content: response.response,
        tool_calls: response.tool_calls,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, assistantMsg]);

      // FIX 7: Notify parent if any calendar tool was used
      if (response.any_tool_used) {
        onEventsChanged?.();
      }
    } catch (error: any) {
      const errorMsg: ChatMessage = {
        id: crypto.randomUUID?.() || Date.now().toString(),
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setIsLoading(false);
    }
  }

  function handleQuickAction(text: string) {
    handleSend(text);
  }

  const isEmpty = messages.length === 0;

  return (
    <div className="flex flex-col h-full">
      {/* Messages area */}
      <div className="flex-1 overflow-y-auto py-4">
        {isEmpty ? (
          <div className="flex flex-col items-center justify-center h-full gap-8 px-4">
            <div className="text-center space-y-3">
              <div className="w-16 h-16 mx-auto bg-gradient-to-br from-accent-blue/20 to-accent-teal/20 rounded-2xl flex items-center justify-center mb-4">
                <span className="text-3xl">🗓️</span>
              </div>
              <h2 className="text-xl font-display font-bold text-text-primary">
                How can I help with your calendar?
              </h2>
              <p className="text-sm text-text-muted max-w-md">
                I can schedule meetings, find free slots, detect conflicts, and manage your events — all through natural conversation.
              </p>
            </div>
            <QuickActions onSelect={handleQuickAction} />
          </div>
        ) : (
          <div className="space-y-1">
            <AnimatePresence>
              {messages.map((msg) =>
                msg.role === 'user' ? (
                  <UserMessage
                    key={msg.id}
                    content={msg.content}
                    timestamp={msg.timestamp}
                  />
                ) : (
                  <AssistantMessage
                    key={msg.id}
                    content={msg.content}
                    timestamp={msg.timestamp}
                    toolCalls={msg.tool_calls}
                  />
                )
              )}
              {isLoading && <TypingIndicator key="typing" />}
            </AnimatePresence>
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Input bar */}
      <InputBar
        onSend={handleSend}
        isLoading={isLoading}
        initialValue={quickActionValue}
      />
    </div>
  );
}
