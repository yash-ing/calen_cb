import { motion } from 'framer-motion';
import { Calendar, Sparkles, Shield, Clock, Zap, MessageSquare, ArrowRight } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

const features = [
  {
    icon: MessageSquare,
    title: 'Natural Language Scheduling',
    description: 'Just type what you want — no forms, no date pickers.',
    color: 'from-blue-500 to-blue-600',
  },
  {
    icon: Zap,
    title: 'AI Function Calling',
    description: 'LLM decides which calendar operation to run, then executes it.',
    color: 'from-teal-500 to-teal-600',
  },
  {
    icon: Shield,
    title: 'Conflict Detection',
    description: 'Automatically checks for overlaps and suggests free alternatives.',
    color: 'from-purple-500 to-purple-600',
  },
  {
    icon: Clock,
    title: 'Timezone Aware',
    description: 'Handles IST, UTC, and cross-timezone meetings seamlessly.',
    color: 'from-amber-500 to-amber-600',
  },
];

export default function LandingPage() {
  const navigate = useNavigate();
  const { isAuthenticated } = useAuth();

  function handleConnect() {
    if (isAuthenticated) {
      navigate('/chat');
    } else {
      // Redirect to backend OAuth
      window.location.href = '/api/auth/google';
    }
  }

  return (
    <div className="min-h-screen bg-bg-base overflow-hidden">
      {/* Gradient orbs background */}
      <div className="fixed inset-0 pointer-events-none">
        <div className="absolute top-[-20%] left-[-10%] w-[600px] h-[600px] bg-accent-blue/8 rounded-full blur-[120px]" />
        <div className="absolute bottom-[-20%] right-[-10%] w-[500px] h-[500px] bg-accent-teal/8 rounded-full blur-[120px]" />
        <div className="absolute top-[40%] right-[20%] w-[300px] h-[300px] bg-accent-purple/5 rounded-full blur-[80px]" />
      </div>

      {/* Navigation */}
      <motion.nav
        initial={{ y: -20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        className="relative z-10 flex items-center justify-between px-6 lg:px-12 py-5"
      >
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-br from-accent-blue to-accent-teal rounded-xl flex items-center justify-center shadow-xl shadow-accent-blue/20">
            <Calendar className="w-5 h-5 text-white" />
          </div>
          <span className="text-xl font-display font-bold text-text-primary">CalendarAI</span>
        </div>
        <button
          onClick={handleConnect}
          className="px-5 py-2.5 rounded-xl bg-bg-surface border border-border hover:border-accent-blue/40 text-sm font-medium text-text-primary hover:text-accent-blue transition-all cursor-pointer"
        >
          {isAuthenticated ? 'Go to Chat' : 'Sign In'}
        </button>
      </motion.nav>

      {/* Hero */}
      <section className="relative z-10 max-w-5xl mx-auto px-6 pt-20 pb-16 text-center">
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.1 }}
        >
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-accent-blue/10 border border-accent-blue/20 text-accent-blue text-sm font-medium mb-8">
            <Sparkles className="w-4 h-4" />
            Powered by AI Function Calling
          </div>

          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-display font-extrabold text-text-primary leading-tight mb-6">
            Manage your calendar{' '}
            <span className="bg-gradient-to-r from-accent-blue via-accent-teal to-accent-purple bg-clip-text text-transparent animate-gradient">
              with just words
            </span>
          </h1>

          <p className="text-lg text-text-muted max-w-2xl mx-auto mb-10 leading-relaxed">
            An AI scheduling assistant that understands natural language, calls the right Google Calendar functions,
            detects conflicts, and suggests free slots — all in one conversation.
          </p>

          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <motion.button
              whileHover={{ scale: 1.03 }}
              whileTap={{ scale: 0.97 }}
              onClick={handleConnect}
              className="inline-flex items-center justify-center gap-2 px-8 py-4 rounded-2xl bg-gradient-to-r from-accent-blue to-accent-blue-hover text-white font-semibold text-base shadow-2xl shadow-accent-blue/25 hover:shadow-accent-blue/40 transition-shadow cursor-pointer"
            >
              <Calendar className="w-5 h-5" />
              {isAuthenticated ? 'Open Chat' : 'Connect Google Calendar'}
              <ArrowRight className="w-5 h-5" />
            </motion.button>
          </div>
        </motion.div>

        {/* Chat preview mockup */}
        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.35 }}
          className="mt-16 max-w-3xl mx-auto"
        >
          <div className="glass-card p-6 rounded-2xl shadow-2xl shadow-black/20">
            <div className="space-y-4">
              {/* User message */}
              <div className="flex justify-end">
                <div className="bg-accent-blue text-white px-4 py-2.5 rounded-2xl rounded-br-sm text-sm max-w-xs">
                  Schedule a team standup tomorrow at 10am for 30 minutes
                </div>
              </div>

              {/* Tool call indicator */}
              <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-bg-elevated/50 border border-dashed border-border-light text-xs w-fit">
                <Zap className="w-3.5 h-3.5 text-accent-teal" />
                <span className="text-text-muted">Called check_conflicts</span>
                <span className="text-accent-teal">→ no conflicts</span>
              </div>
              <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-bg-elevated/50 border border-dashed border-border-light text-xs w-fit">
                <Calendar className="w-3.5 h-3.5 text-accent-teal" />
                <span className="text-text-muted">Called create_event</span>
                <span className="text-accent-teal">→ 'Team Standup'</span>
              </div>

              {/* Assistant message */}
              <div className="flex items-start gap-3">
                <div className="w-7 h-7 rounded-full bg-gradient-to-br from-accent-teal to-accent-blue flex items-center justify-center flex-shrink-0">
                  <span className="text-white text-[10px] font-bold">AI</span>
                </div>
                <div className="bg-bg-surface border-l-2 border-accent-teal px-4 py-2.5 rounded-2xl rounded-tl-sm text-sm text-text-primary max-w-sm">
                  Done! ✅ I've scheduled <strong>Team Standup</strong> for tomorrow at <strong>10:00 AM IST</strong> for 30 minutes.
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      </section>

      {/* Features */}
      <section className="relative z-10 max-w-5xl mx-auto px-6 py-16">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {features.map((f, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.5 + i * 0.1, duration: 0.4 }}
              className="glass-card p-5 rounded-xl hover:border-accent-blue/30 transition-all group"
            >
              <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${f.color} flex items-center justify-center mb-3 shadow-lg group-hover:scale-110 transition-transform`}>
                <f.icon className="w-5 h-5 text-white" />
              </div>
              <h3 className="text-sm font-semibold text-text-primary mb-1.5">{f.title}</h3>
              <p className="text-xs text-text-muted leading-relaxed">{f.description}</p>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Footer */}
      <footer className="relative z-10 text-center py-8 text-xs text-text-muted border-t border-border/30">
        <p>Built with Groq LLM • Google Calendar API • FastAPI • React + TypeScript</p>
      </footer>
    </div>
  );
}
