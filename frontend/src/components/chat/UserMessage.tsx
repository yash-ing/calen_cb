import { motion } from 'framer-motion';

interface UserMessageProps {
  content: string;
  timestamp: Date;
}

export default function UserMessage({ content, timestamp }: UserMessageProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10, scale: 0.97 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.3 }}
      className="flex justify-end px-4 py-1.5"
    >
      <div className="max-w-[75%]">
        <div className="bg-accent-blue text-white px-4 py-2.5 rounded-2xl rounded-br-sm shadow-lg shadow-accent-blue/10">
          <p className="text-sm leading-relaxed whitespace-pre-wrap">{content}</p>
        </div>
        <p className="text-[11px] text-text-muted mt-1 text-right mr-1">
          {timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </p>
      </div>
    </motion.div>
  );
}
