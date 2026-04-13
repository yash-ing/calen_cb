import { motion } from 'framer-motion';
import { Clock, ExternalLink } from 'lucide-react';
import type { CalendarEventData } from '../../api/calendar';

interface DayEventListProps {
  date: Date;
  events: CalendarEventData[];
  isLoading: boolean;
}

const eventColors: Record<string, string> = {
  '#2563EB': 'bg-accent-blue/20 border-accent-blue/40',
  '#0D9488': 'bg-accent-teal/20 border-accent-teal/40',
  '#8B5CF6': 'bg-accent-purple/20 border-accent-purple/40',
  '#F59E0B': 'bg-amber-500/20 border-amber-500/40',
  '#EF4444': 'bg-red-500/20 border-red-500/40',
};

function formatTime12(time24: string): string {
  const [h, m] = time24.split(':');
  const hour = parseInt(h);
  const ampm = hour >= 12 ? 'PM' : 'AM';
  const h12 = hour % 12 || 12;
  return `${h12}:${m} ${ampm}`;
}

function formatDateLabel(date: Date): string {
  const today = new Date();
  const tomorrow = new Date(today);
  tomorrow.setDate(tomorrow.getDate() + 1);

  if (date.toDateString() === today.toDateString()) return "Today's Events";
  if (date.toDateString() === tomorrow.toDateString()) return "Tomorrow's Events";
  return date.toLocaleDateString('en-US', { weekday: 'long', month: 'short', day: 'numeric' });
}

export default function DayEventList({ date, events, isLoading }: DayEventListProps) {
  const label = formatDateLabel(date);

  return (
    <div className="px-4 py-3 flex-1 overflow-y-auto">
      <h3 className="text-xs font-semibold text-text-muted uppercase tracking-wider mb-3">
        {label}
      </h3>

      {isLoading ? (
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <div
              key={i}
              className="h-16 rounded-xl bg-bg-elevated/50 animate-pulse"
              style={{
                background: 'linear-gradient(90deg, var(--color-bg-elevated) 25%, var(--color-bg-surface) 50%, var(--color-bg-elevated) 75%)',
                backgroundSize: '200% 100%',
                animation: 'shimmer 1.5s infinite',
              }}
            />
          ))}
        </div>
      ) : events.length === 0 ? (
        <div className="text-center py-8">
          <div className="text-3xl mb-2">🏖️</div>
          <p className="text-sm text-text-muted">No events scheduled</p>
          <p className="text-xs text-text-muted mt-1">Your day is free!</p>
        </div>
      ) : (
        <div className="space-y-2">
          {events.map((event, i) => {
            const colorClass = eventColors[event.color || ''] || 'bg-accent-blue/15 border-accent-blue/30';
            return (
              <motion.div
                key={event.event_id || i}
                initial={{ opacity: 0, x: -8 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.05 }}
                className={`flex items-start gap-3 p-3 rounded-xl border ${colorClass} hover:scale-[1.02] transition-transform cursor-default`}
              >
                <div className="flex flex-col items-center min-w-[52px]">
                  <span className="text-xs font-semibold text-text-primary">
                    {formatTime12(event.start_time)}
                  </span>
                  <span className="text-[10px] text-text-muted">
                    {formatTime12(event.end_time)}
                  </span>
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-text-primary truncate">
                    {event.title}
                  </p>
                  <div className="flex items-center gap-1 mt-0.5">
                    <Clock className="w-3 h-3 text-text-muted" />
                    <span className="text-[11px] text-text-muted">
                      {event.duration_minutes} min
                    </span>
                  </div>
                </div>
                {event.html_link && (
                  <a
                    href={event.html_link}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-text-muted hover:text-accent-blue transition-colors flex-shrink-0"
                  >
                    <ExternalLink className="w-3.5 h-3.5" />
                  </a>
                )}
              </motion.div>
            );
          })}
        </div>
      )}
    </div>
  );
}
