import { motion } from 'framer-motion';

interface QuickActionsProps {
  onSelect: (text: string) => void;
}

const suggestions = [
  { emoji: '📅', text: "What's on my calendar today?" },
  { emoji: '✨', text: 'Schedule a meeting for tomorrow at 2pm' },
  { emoji: '🔍', text: 'Find me a free 1-hour slot this week' },
  { emoji: '🔄', text: 'Move my next meeting to Friday afternoon' },
];

export default function QuickActions({ onSelect }: QuickActionsProps) {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 max-w-2xl mx-auto px-4">
      {suggestions.map((s, i) => (
        <motion.button
          key={i}
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 + i * 0.08, duration: 0.4 }}
          onClick={() => onSelect(s.text)}
          className="group flex items-center gap-3 px-4 py-3.5 rounded-xl bg-bg-surface/60 border border-border hover:border-accent-blue/40 hover:bg-bg-elevated/60 transition-all duration-200 text-left cursor-pointer"
        >
          <span className="text-lg flex-shrink-0">{s.emoji}</span>
          <span className="text-sm text-text-secondary group-hover:text-text-primary transition-colors">
            {s.text}
          </span>
        </motion.button>
      ))}
    </div>
  );
}
