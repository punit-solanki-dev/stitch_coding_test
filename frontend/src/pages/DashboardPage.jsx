import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { ticketApi } from '../api';
import TicketList from '../components/TicketList';
import CreateTicketModal from '../components/CreateTicketModal';

export default function DashboardPage({ addToast }) {
  const [stats, setStats] = useState(null);
  const [showCreate, setShowCreate] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);
  const navigate = useNavigate();

  useEffect(() => {
    loadStats();
  }, [refreshKey]);

  useEffect(() => {
    // Realtime update handler
    const handleUpdate = () => {
      refresh();
    };
    window.addEventListener('ticket_ai_started', handleUpdate);
    window.addEventListener('ticket_ai_processed', handleUpdate);
    return () => {
      window.removeEventListener('ticket_ai_started', handleUpdate);
      window.removeEventListener('ticket_ai_processed', handleUpdate);
    };
  }, []);

  async function loadStats() {
    try {
      const res = await ticketApi.stats();
      setStats(res.data);
    } catch (_) {}
  }

  function refresh() {
    setRefreshKey(k => k + 1);
  }

  const statCards = stats ? [
    { label: 'Total',       value: stats.total,       cls: 'text-accent' },
    { label: 'Open',        value: stats.open,        cls: 'text-status-open' },
    { label: 'In Progress', value: stats.in_progress, cls: 'text-status-progress' },
    { label: 'Resolved',    value: stats.resolved,    cls: 'text-status-resolved' },
    { label: 'Closed',      value: stats.closed,      cls: 'text-status-closed' },
    { label: 'Spam',        value: stats.spam_detected, cls: 'text-priority-critical' },
  ] : [];

  return (
    <>
      <div className="flex items-center justify-between mb-7">
        <div>
          <h2 className="text-2xl font-bold tracking-tight">Tickets</h2>
          <p className="text-sm text-text-secondary mt-1">Manage customer support tickets</p>
        </div>
        <button onClick={() => setShowCreate(true)}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-gradient-to-br from-accent to-accent-light text-white text-sm font-semibold hover:-translate-y-0.5 hover:shadow-lg hover:shadow-accent/40 transition-all cursor-pointer">
          + New Ticket
        </button>
      </div>

      {/* Stats */}
      {stats && (
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-4 mb-7">
          {statCards.map(card => (
            <div key={card.label} className="bg-bg-card border border-border rounded-xl p-5 hover:border-border-hover hover:-translate-y-0.5 hover:shadow-[0_0_30px_rgba(108,92,231,0.15)] transition-all relative overflow-hidden group">
              <div className="absolute top-0 left-0 right-0 h-[3px] bg-gradient-to-r from-accent to-accent-light opacity-0 group-hover:opacity-100 transition-opacity" />
              <div className={`text-3xl font-extrabold leading-none mb-1.5 ${card.cls}`}>{card.value}</div>
              <div className="text-[0.7rem] text-text-secondary uppercase tracking-wider font-semibold">{card.label}</div>
            </div>
          ))}
        </div>
      )}

      <TicketList onSelect={(id) => navigate(`/tickets/${id}`)} refreshKey={refreshKey} addToast={addToast} />

      {showCreate && <CreateTicketModal onClose={() => setShowCreate(false)} onCreated={refresh} addToast={addToast} />}
    </>
  );
}
