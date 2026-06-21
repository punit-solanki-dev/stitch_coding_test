import { useState, useCallback } from 'react';

export function useToast() {
  const [toasts, setToasts] = useState([]);
  const addToast = useCallback((message, type = 'info') => {
    const id = Date.now();
    setToasts(prev => [...prev, { id, message, type }]);
    setTimeout(() => setToasts(prev => prev.filter(t => t.id !== id)), 4000);
  }, []);
  return { toasts, addToast };
}

export function ToastContainer({ toasts }) {
  if (!toasts.length) return null;
  const borderMap = { success: 'border-l-emerald-400', error: 'border-l-red-500', info: 'border-l-blue-400' };
  const iconMap = { success: '✓', error: '✕', info: 'ℹ' };
  return (
    <div className="fixed top-5 right-5 z-[2000] flex flex-col gap-2">
      {toasts.map(t => (
        <div key={t.id} className={`bg-bg-card border border-border rounded-lg px-5 py-3.5 text-sm shadow-lg animate-slide-in flex items-center gap-3 min-w-[280px] border-l-[3px] ${borderMap[t.type] || borderMap.info}`}>
          <span className="opacity-70">{iconMap[t.type] || iconMap.info}</span>
          <span>{t.message}</span>
        </div>
      ))}
    </div>
  );
}

const statusStyles = {
  OPEN: 'bg-status-open/15 text-status-open',
  IN_PROGRESS: 'bg-status-progress/15 text-status-progress',
  RESOLVED: 'bg-status-resolved/15 text-status-resolved',
  CLOSED: 'bg-status-closed/15 text-status-closed',
};

const priorityStyles = {
  LOW: 'bg-priority-low/15 text-priority-low',
  MEDIUM: 'bg-priority-medium/15 text-priority-medium',
  HIGH: 'bg-priority-high/15 text-priority-high',
  CRITICAL: 'bg-priority-critical/15 text-priority-critical',
};

export function StatusBadge({ status }) {
  return (
    <span className={`inline-flex items-center px-2.5 py-1 rounded-full text-[0.7rem] font-bold uppercase tracking-wide ${statusStyles[status] || ''}`}>
      {status.replace('_', ' ')}
    </span>
  );
}

export function PriorityBadge({ priority }) {
  return (
    <span className={`inline-flex items-center px-2.5 py-1 rounded-full text-[0.7rem] font-bold uppercase tracking-wide ${priorityStyles[priority] || ''}`}>
      {priority}
    </span>
  );
}

export function LoadingSpinner() {
  return (
    <div className="flex items-center justify-center py-16">
      <div className="w-10 h-10 border-[3px] border-border border-t-accent rounded-full animate-spin-custom" />
    </div>
  );
}

export function EmptyState({ icon = '📋', message = 'No data found' }) {
  return (
    <div className="text-center py-16 text-text-muted">
      <div className="text-5xl mb-4 opacity-50">{icon}</div>
      <p className="text-sm">{message}</p>
    </div>
  );
}

export function formatDate(dateStr) {
  if (!dateStr) return '—';
  return new Date(dateStr).toLocaleDateString('en-US', {
    year: 'numeric', month: 'short', day: 'numeric',
    hour: '2-digit', minute: '2-digit',
  });
}
