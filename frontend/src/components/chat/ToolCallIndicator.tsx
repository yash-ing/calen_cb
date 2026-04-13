import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronDown, ChevronUp, Zap, Calendar, Search, Trash2, Edit3, AlertTriangle } from 'lucide-react';
import type { ToolCallRecord } from '../../api/chat';

interface ToolCallIndicatorProps {
  toolCall: ToolCallRecord;
}

const fnIcons: Record<string, any> = {
  create_event: Calendar,
  list_events: Search,
  check_conflicts: AlertTriangle,
  find_free_slot: Search,
  update_event: Edit3,
  delete_event: Trash2,
};

const fnLabels: Record<string, string> = {
  create_event: 'Created event',
  list_events: 'Listed events',
  check_conflicts: 'Checked conflicts',
  find_free_slot: 'Found free slots',
  update_event: 'Updated event',
  delete_event: 'Deleted event',
};

export default function ToolCallIndicator({ toolCall }: ToolCallIndicatorProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  const Icon = fnIcons[toolCall.function_name] || Zap;
  const label = fnLabels[toolCall.function_name] || toolCall.function_name;

  // Get a short preview of the args
  const preview = toolCall.arguments.title
    || toolCall.arguments.date
    || toolCall.arguments.event_id
    || '';

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="ml-11 mb-1"
    >
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-bg-elevated/50 border border-dashed border-border-light hover:border-accent-teal/40 transition-all text-xs group cursor-pointer"
      >
        <Icon className="w-3.5 h-3.5 text-accent-teal" />
        <span className="text-text-muted group-hover:text-text-secondary transition-colors">
          {label}
        </span>
        {preview && (
          <span className="text-accent-teal font-medium">
            → {preview.length > 30 ? preview.slice(0, 30) + '...' : preview}
          </span>
        )}
        <span className="text-text-muted ml-auto">
          {toolCall.duration_ms}ms
        </span>
        {isExpanded ? (
          <ChevronUp className="w-3 h-3 text-text-muted" />
        ) : (
          <ChevronDown className="w-3 h-3 text-text-muted" />
        )}
      </button>

      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="overflow-hidden"
          >
            <div className="mt-1 p-3 rounded-lg bg-bg-base border border-border text-xs font-mono">
              <div className="mb-2">
                <span className="text-accent-blue font-semibold">Arguments:</span>
                <pre className="mt-1 text-text-secondary whitespace-pre-wrap overflow-x-auto">
                  {JSON.stringify(toolCall.arguments, null, 2)}
                </pre>
              </div>
              <div>
                <span className="text-accent-teal font-semibold">Result:</span>
                <pre className="mt-1 text-text-secondary whitespace-pre-wrap overflow-x-auto">
                  {JSON.stringify(toolCall.result, null, 2)}
                </pre>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
