import { useState, useEffect } from 'react';
import { ticketApi, agentApi } from '../api';
import { StatusBadge, PriorityBadge, LoadingSpinner, formatDate } from './Common';

const VALID_TRANSITIONS = {
  OPEN: ['IN_PROGRESS', 'CLOSED'],
  IN_PROGRESS: ['RESOLVED', 'OPEN'],
  RESOLVED: ['CLOSED', 'OPEN'],
  CLOSED: ['OPEN'],
};

export default function TicketDetail({ ticketId, onBack, addToast, onRefresh }) {
  const [ticket, setTicket] = useState(null);
  const [agents, setAgents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState(false);

  useEffect(() => {
    loadTicket();
    loadAgents();
  }, [ticketId]);

  useEffect(() => {
    const handleProcessed = (e) => {
      const payload = e.detail;
      if (payload.ticket_id === ticketId) {
        // Update local state in place to show AI details instantly
        setTicket(prev => {
          if (!prev) return prev;
          return {
            ...prev,
            ai_summary: payload.data.ai_summary,
            is_spam: payload.data.is_spam,
            ai_suggested_priority: payload.data.ai_suggested_priority,
            department: payload.data.department
          };
        });
        // Silent reload of the full ticket data to populate events timeline
        loadTicketSilent();
      }
    };
    window.addEventListener('ticket_ai_processed', handleProcessed);
    return () => {
      window.removeEventListener('ticket_ai_processed', handleProcessed);
    };
  }, [ticketId]);

  async function loadTicket() {
    setLoading(true);
    try { const res = await ticketApi.get(ticketId); setTicket(res.data); }
    catch (err) { addToast(err.message, 'error'); }
    finally { setLoading(false); }
  }

  async function loadTicketSilent() {
    try { const res = await ticketApi.get(ticketId); setTicket(res.data); }
    catch (_) {}
  }

  async function loadAgents() {
    try { const res = await agentApi.list(); setAgents(res.data || []); } catch (_) {}
  }

  async function handleStatusChange(newStatus) {
    setUpdating(true);
    try {
      await ticketApi.updateStatus(ticketId, { status: newStatus, performed_by: 'Dashboard User' });
      addToast(`Status updated to ${newStatus.replace('_', ' ')}`, 'success');
      loadTicket(); onRefresh();
    } catch (err) { addToast(err.message, 'error'); }
    finally { setUpdating(false); }
  }

  async function handleAssign(agentId) {
    if (!agentId) return;
    try {
      await ticketApi.assign(ticketId, { agent_id: agentId });
      addToast('Ticket assigned', 'success');
      loadTicket(); onRefresh();
    } catch (err) { addToast(err.message, 'error'); }
  }

  if (loading) return <LoadingSpinner />;
  if (!ticket) return null;

  const allowed = VALID_TRANSITIONS[ticket.status] || [];

  return (
    <div className="max-w-4xl">
      <button onClick={onBack} className="text-text-secondary hover:text-text-primary text-sm mb-4 transition-colors">← Back to Tickets</button>

      {/* Header */}
      <div className="mb-6">
        <h2 className="text-2xl font-bold tracking-tight mb-2">{ticket.subject}</h2>
        <div className="flex gap-3 flex-wrap items-center">
          <StatusBadge status={ticket.status} />
          <PriorityBadge priority={ticket.priority} />
          {ticket.is_spam && <span className="inline-flex px-2.5 py-1 rounded-full text-[0.7rem] font-bold bg-priority-critical/15 text-priority-critical">⚠ SPAM</span>}
          <span className="text-sm text-text-secondary">by {ticket.customer_name}</span>
          <span className="text-text-muted">•</span>
          <span className="text-sm text-text-secondary">{formatDate(ticket.created_at)}</span>
        </div>
      </div>

      {/* AI Summary */}
      {ticket.ai_summary && (
        <div className="bg-accent/[0.08] border border-accent/20 rounded-xl p-5 mb-6">
          <h4 className="text-[0.78rem] uppercase tracking-wider text-accent font-bold mb-2 flex items-center gap-1.5">✨ AI Summary</h4>
          <p className="text-sm text-text-secondary leading-relaxed">{ticket.ai_summary}</p>
          {ticket.ai_suggested_priority && (
            <p className="mt-2 text-[0.82rem]"><strong className="text-text-primary">AI Priority:</strong> <PriorityBadge priority={ticket.ai_suggested_priority} /></p>
          )}
          {ticket.department && (
            <p className="mt-1 text-[0.82rem] text-text-secondary"><strong className="text-text-primary">Department:</strong> {ticket.department}</p>
          )}
        </div>
      )}

      {/* Body Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-[2fr_1fr] gap-6 mb-6">
        <div>
          {/* Description */}
          <div className="bg-bg-card border border-border rounded-xl p-6">
            <h4 className="text-[0.78rem] uppercase tracking-wider text-text-muted font-bold mb-3">Description</h4>
            <p className="text-text-secondary leading-7 text-sm">{ticket.description}</p>
          </div>

          {/* Timeline */}
          {ticket.events?.length > 0 && (
            <div className="bg-bg-card border border-border rounded-xl p-6 mt-4">
              <h4 className="text-[0.78rem] uppercase tracking-wider text-text-muted font-bold mb-4">Activity Timeline</h4>
              <div className="relative pl-6 before:content-[''] before:absolute before:left-[7px] before:top-0 before:bottom-0 before:w-0.5 before:bg-border">
                {[...ticket.events].sort((a, b) => new Date(b.created_at) - new Date(a.created_at)).map(ev => (
                  <div key={ev.id} className="relative pb-5 before:content-[''] before:absolute before:-left-[17px] before:top-1 before:w-2.5 before:h-2.5 before:rounded-full before:bg-accent before:border-2 before:border-bg-card">
                    <div className="text-sm font-semibold">{ev.event_type.replace(/_/g, ' ')}</div>
                    <div className="text-xs text-text-muted">{ev.performed_by && `by ${ev.performed_by} • `}{formatDate(ev.created_at)}</div>
                    {ev.notes && <div className="text-[0.82rem] text-text-secondary mt-1">{ev.notes}</div>}
                    {ev.old_value && ev.new_value && <div className="text-[0.82rem] text-text-secondary mt-1">{ev.old_value} → {ev.new_value}</div>}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Sidebar */}
        <div className="space-y-3">
          <div className="bg-bg-card border border-border rounded-xl p-5">
            <h4 className="text-[0.78rem] uppercase tracking-wider text-text-muted font-bold mb-4">Details</h4>
            {[
              ['Status', <StatusBadge status={ticket.status} />],
              ['Priority', <PriorityBadge priority={ticket.priority} />],
              ['Category', ticket.category.replace('_', ' ')],
              ['Customer', ticket.customer_name],
              ['Email', ticket.customer_email],
            ].map(([label, val], i) => (
              <div key={i} className="flex justify-between items-center py-2 border-b border-border/40 last:border-0">
                <span className="text-[0.82rem] text-text-secondary">{label}</span>
                <span className="text-[0.85rem] font-semibold">{val}</span>
              </div>
            ))}
          </div>

          <div className="bg-bg-card border border-border rounded-xl p-5">
            <h4 className="text-[0.78rem] uppercase tracking-wider text-text-muted font-bold mb-3">Actions</h4>
            <div className="flex flex-col gap-2">
              {allowed.map(s => (
                <button key={s} onClick={() => handleStatusChange(s)} disabled={updating}
                  className="w-full px-3 py-2 rounded-lg border border-border text-sm font-medium text-text-primary hover:bg-accent/10 hover:border-border-hover transition-colors disabled:opacity-50">
                  Move to {s.replace('_', ' ')}
                </button>
              ))}
            </div>
          </div>

          <div className="bg-bg-card border border-border rounded-xl p-5">
            <h4 className="text-[0.78rem] uppercase tracking-wider text-text-muted font-bold mb-3">Assign Agent</h4>
            <select value={ticket.assigned_agent_id || ''} onChange={e => handleAssign(e.target.value)}
              className="w-full px-3 py-2.5 bg-bg-input border border-border rounded-lg text-text-primary text-sm outline-none focus:border-accent transition-colors appearance-none">
              <option value="">Unassigned</option>
              {agents.map(a => <option key={a.id} value={a.id}>{a.name} ({a.department || 'N/A'})</option>)}
            </select>
          </div>
        </div>
      </div>
    </div>
  );
}
