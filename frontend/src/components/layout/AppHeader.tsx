import { Calendar, Clock, LogOut, User, Sparkles } from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';
import { motion } from 'framer-motion';

export default function AppHeader() {
  const { user, logout, isAuthenticated } = useAuth();
  const timezone = Intl.DateTimeFormat().resolvedOptions().timeZone;

  return (
    <motion.header
      initial={{ y: -20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      className="flex items-center justify-between px-6 py-3 border-b border-border bg-bg-surface/80 backdrop-blur-xl z-50"
    >
      {/* Logo */}
      <div className="flex items-center gap-3">
        <div className="w-9 h-9 bg-gradient-to-br from-accent-blue to-accent-teal rounded-xl flex items-center justify-center shadow-lg shadow-accent-blue/20">
          <Calendar className="w-5 h-5 text-white" />
        </div>
        <div className="flex items-center gap-2">
          <h1 className="text-lg font-display font-bold text-text-primary">
            CalendarAI
          </h1>
          <span className="flex items-center gap-1 px-2 py-0.5 rounded-full bg-accent-teal/15 text-accent-teal text-xs font-semibold">
            <Sparkles className="w-3 h-3" />
            AI
          </span>
        </div>
      </div>

      {/* Right section */}
      <div className="flex items-center gap-4">
        {/* Timezone badge */}
        <div className="hidden sm:flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-bg-elevated/60 text-text-muted text-xs font-medium">
          <Clock className="w-3.5 h-3.5" />
          {timezone}
        </div>

        {/* User menu */}
        {isAuthenticated && user && (
          <div className="flex items-center gap-3">
            <div className="hidden md:block text-right">
              <p className="text-sm font-medium text-text-primary">{user.name}</p>
              <p className="text-xs text-text-muted">{user.email}</p>
            </div>
            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-accent-purple to-accent-blue flex items-center justify-center">
              <User className="w-4 h-4 text-white" />
            </div>
            <button
              onClick={logout}
              className="p-2 rounded-lg hover:bg-bg-elevated text-text-muted hover:text-text-primary transition-colors"
              title="Logout"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        )}
      </div>
    </motion.header>
  );
}
