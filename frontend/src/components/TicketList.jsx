import { useState, useEffect } from 'react';
import { ticketApi } from '../api';
import { StatusBadge, PriorityBadge, LoadingSpinner, EmptyState, formatDate } from './Common';

const STATUSES = ['', 'OPEN', 'IN_PROGRESS', 'RESOLVED', 'CLOSED'];
const PRIORITIES = ['', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL'];
const CATEGORIES = ['', 'BILLING', 'TECHNICAL', 'GENERAL', 'ACCOUNT', 'BUG_REPORT', 'FEATURE_REQUEST'];

export default function TicketList({ onSelect, refreshKey, addToast }) {
  const [tickets, setTickets] = useState([]);
  const [pagination, setPagination] = useState(null);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({ status: '', priority: '', category: '', page: 1 });

  useEffect(() => { loadTickets(); }, [filters, refreshKey]);

  async function loadTickets() {
    setLoading(true);
    try {
      const params = { page: filters.page, page_size: 10 };
      if (filters.status) params.status = filters.status;
      if (filters.priority) params.priority = filters.priority;
      if (filters.category) params.category = filters.category;
      const res = await ticketApi.list(params);
      setTickets(res.data);
      setPagination(res.pagination);
    } catch (err) { addToast(err.message, 'error'); }
    finally { setLoading(false); }
  }

  const selectCls = "px-3 py-1.5 bg-bg-input border border-border rounded-lg text-text-primary text-xs font-medium outline-none focus:border-accent transition-colors appearance-none cursor-pointer";

  return (
    <div className="bg-bg-card border border-border rounded-xl overflow-hidden">
      {/* Filters */}
      <div className="flex gap-3 px-5 py-4 border-b border-border flex-wrap items-center">
        <select className={selectCls} value={filters.status} onChange={e => setFilters(p => ({ ...p, status: e.target.value, page: 1 }))}>
          <option value="">All Statuses</option>
          {STATUSES.filter(Boolean).map(s => <option key={s} value={s}>{s.replace('_', ' ')}</option>)}
        </select>
        <select className={selectCls} value={filters.priority} onChange={e => setFilters(p => ({ ...p, priority: e.target.value, page: 1 }))}>
          <option value="">All Priorities</option>
          {PRIORITIES.filter(Boolean).map(p => <option key={p} value={p}>{p}</option>)}
        </select>
        <select className={selectCls} value={filters.category} onChange={e => setFilters(p => ({ ...p, category: e.target.value, page: 1 }))}>
          <option value="">All Categories</option>
          {CATEGORIES.filter(Boolean).map(c => <option key={c} value={c}>{c.replace('_', ' ')}</option>)}
        </select>
      </div>

      {loading ? <LoadingSpinner /> : tickets.length === 0 ? (
        <EmptyState icon="🎫" message="No tickets found. Create one to get started!" />
      ) : (
        <>
          <table className="w-full border-collapse">
            <thead>
              <tr>
                {['Subject', 'Customer', 'Status', 'Priority', 'Category', 'Created'].map(h => (
                  <th key={h} className="text-left px-5 py-3.5 text-[0.7rem] font-bold uppercase tracking-wider text-text-muted border-b border-border">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {tickets.map(t => (
                <tr key={t.id} onClick={() => onSelect(t.id)} className="hover:bg-bg-card-hover transition-colors cursor-pointer">
                  <td className="px-5 py-3.5 text-sm">
                    <div className="font-semibold mb-0.5">{t.subject}</div>
                    {t.is_spam && <span className="inline-flex px-2 py-0.5 rounded-full text-[0.6rem] font-bold bg-priority-critical/15 text-priority-critical">⚠ SPAM</span>}
                  </td>
                  <td className="px-5 py-3.5">
                    <div className="text-[0.82rem]">{t.customer_name}</div>
                    <div className="text-xs text-text-muted">{t.customer_email}</div>
                  </td>
                  <td className="px-5 py-3.5"><StatusBadge status={t.status} /></td>
                  <td className="px-5 py-3.5"><PriorityBadge priority={t.priority} /></td>
                  <td className="px-5 py-3.5 text-xs text-text-secondary">{t.category.replace('_', ' ')}</td>
                  <td className="px-5 py-3.5 text-xs text-text-muted">{formatDate(t.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>

          {pagination && (
            <div className="flex items-center justify-center gap-3 py-4">
              <button disabled={!pagination.has_prev} onClick={() => setFilters(p => ({ ...p, page: p.page - 1 }))}
                className="px-4 py-1.5 rounded-lg border border-border text-text-secondary text-xs font-medium hover:bg-accent/10 hover:border-border-hover hover:text-text-primary transition-colors disabled:opacity-40 disabled:cursor-not-allowed">
                ← Prev
              </button>
              <span className="text-xs text-text-muted px-2">Page {pagination.page} of {pagination.total_pages} ({pagination.total_count} total)</span>
              <button disabled={!pagination.has_next} onClick={() => setFilters(p => ({ ...p, page: p.page + 1 }))}
                className="px-4 py-1.5 rounded-lg border border-border text-text-secondary text-xs font-medium hover:bg-accent/10 hover:border-border-hover hover:text-text-primary transition-colors disabled:opacity-40 disabled:cursor-not-allowed">
                Next →
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
