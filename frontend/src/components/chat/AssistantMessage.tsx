import { motion } from 'framer-motion';
import ReactMarkdown from 'react-markdown';
import type { ToolCallRecord } from '../../api/chat';
import ToolCallIndicator from './ToolCallIndicator';

interface AssistantMessageProps {
  content: string;
  timestamp: Date;
  toolCalls?: ToolCallRecord[];
}

export default function AssistantMessage({ content, timestamp, toolCalls }: AssistantMessageProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10, scale: 0.97 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.3 }}
      className="px-4 py-1.5"
    >
      {/* Tool call indicators */}
      {toolCalls && toolCalls.length > 0 && (
        <div className="mb-2 space-y-1">
          {toolCalls.map((tc, i) => (
            <ToolCallIndicator key={i} toolCall={tc} />
          ))}
        </div>
      )}

      {/* Message bubble */}
      <div className="flex items-start gap-3">
        {/* AI Avatar */}
        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-accent-teal to-accent-blue flex items-center justify-center flex-shrink-0 mt-0.5 shadow-md shadow-accent-teal/20">
          <span className="text-white text-xs font-bold">AI</span>
        </div>

        <div className="flex-1 max-w-[85%]">
          <div className="bg-bg-surface border-l-2 border-accent-teal px-4 py-2.5 rounded-2xl rounded-tl-sm">
            <div className="chat-markdown text-sm text-text-primary leading-relaxed">
              <ReactMarkdown>{content}</ReactMarkdown>
            </div>
          </div>
          <p className="text-[11px] text-text-muted mt-1 ml-1">
            {timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
          </p>
        </div>
      </div>
    </motion.div>
  );
}
