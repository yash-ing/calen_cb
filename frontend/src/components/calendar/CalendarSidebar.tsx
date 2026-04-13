import { useState, useEffect, useCallback } from 'react';
import { PanelRightClose, PanelRightOpen } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import MiniMonthView from './MiniMonthView';
import DayEventList from './DayEventList';
import { getEvents, getMonthEvents, type CalendarEventData } from '../../api/calendar';

interface CalendarSidebarProps {
  refreshTrigger: number; // Increment to force refresh
}

export default function CalendarSidebar({ refreshTrigger }: CalendarSidebarProps) {
  const [selectedDate, setSelectedDate] = useState(new Date());
  const [events, setEvents] = useState<CalendarEventData[]>([]);
  const [eventDates, setEventDates] = useState<Set<string>>(new Set());
  const [isLoading, setIsLoading] = useState(false);
  const [isCollapsed, setIsCollapsed] = useState(false);

  const timezone = Intl.DateTimeFormat().resolvedOptions().timeZone || 'Asia/Kolkata';

  // Fetch events for selected date
  const fetchDayEvents = useCallback(async () => {
    setIsLoading(true);
    try {
      const dateStr = formatDateKey(selectedDate);
      const result = await getEvents({ date: dateStr, timezone });
      setEvents(result.events);
    } catch (err) {
      console.error('Failed to fetch events:', err);
    } finally {
      setIsLoading(false);
    }
  }, [selectedDate, timezone]);

  // Fetch month events for dots
  const fetchMonthEvents = useCallback(async () => {
    try {
      const result = await getMonthEvents(
        selectedDate.getFullYear(),
        selectedDate.getMonth() + 1,
        timezone
      );
      setEventDates(new Set(Object.keys(result.events_by_date)));
    } catch (err) {
      console.error('Failed to fetch month events:', err);
    }
  }, [selectedDate.getFullYear(), selectedDate.getMonth(), timezone]);

  useEffect(() => {
    fetchDayEvents();
  }, [fetchDayEvents, refreshTrigger]);

  useEffect(() => {
    fetchMonthEvents();
  }, [fetchMonthEvents, refreshTrigger]);

  function formatDateKey(d: Date): string {
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  }

  return (
    <>
      {/* Mobile toggle */}
      <button
        onClick={() => setIsCollapsed(!isCollapsed)}
        className="lg:hidden fixed bottom-20 right-4 z-40 w-10 h-10 bg-accent-blue rounded-xl flex items-center justify-center shadow-lg shadow-accent-blue/25 cursor-pointer"
      >
        {isCollapsed ? (
          <PanelRightOpen className="w-5 h-5 text-white" />
        ) : (
          <PanelRightClose className="w-5 h-5 text-white" />
        )}
      </button>

      <AnimatePresence>
        {!isCollapsed && (
          <motion.aside
            initial={{ x: 20, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: 20, opacity: 0 }}
            transition={{ duration: 0.25 }}
            className="w-full lg:w-[340px] xl:w-[380px] border-l border-border bg-bg-surface/50 flex flex-col h-full overflow-hidden flex-shrink-0"
          >
            <MiniMonthView
              selectedDate={selectedDate}
              onDateSelect={setSelectedDate}
              eventDates={eventDates}
            />

            <div className="border-t border-border" />

            <DayEventList
              date={selectedDate}
              events={events}
              isLoading={isLoading}
            />
          </motion.aside>
        )}
      </AnimatePresence>
    </>
  );
}
