import { useState, useMemo } from 'react';
import AppHeader from '../components/layout/AppHeader';
import ChatPanel from '../components/chat/ChatPanel';
import CalendarSidebar from '../components/calendar/CalendarSidebar';

export default function ChatPage() {
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  // Generate a stable session ID for this tab
  const sessionId = useMemo(() => {
    let sid = sessionStorage.getItem('chat_session_id');
    if (!sid) {
      sid = crypto.randomUUID?.() || `session-${Date.now()}`;
      sessionStorage.setItem('chat_session_id', sid);
    }
    return sid;
  }, []);

  function handleEventsChanged() {
    setRefreshTrigger((prev) => prev + 1);
  }

  return (
    <div className="h-screen flex flex-col bg-bg-base overflow-hidden">
      <AppHeader />

      <div className="flex-1 flex overflow-hidden">
        {/* Chat Panel — takes remaining space */}
        <main className="flex-1 flex flex-col min-w-0">
          <ChatPanel
            sessionId={sessionId}
            onEventsChanged={handleEventsChanged}
          />
        </main>

        {/* Calendar Sidebar — fixed width on desktop, collapsible on mobile */}
        <CalendarSidebar refreshTrigger={refreshTrigger} />
      </div>
    </div>
  );
}
