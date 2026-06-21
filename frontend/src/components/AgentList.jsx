import { useState, useEffect } from 'react';
import { agentApi } from '../api';
import { LoadingSpinner, EmptyState } from './Common';

export default function AgentList({ addToast }) {
  const [agents, setAgents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [form, setForm] = useState({ name: '', email: '', department: '' });
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => { loadAgents(); }, []);

  async function loadAgents() {
    setLoading(true);
    try { const res = await agentApi.list(); setAgents(res.data || []); }
    catch (err) { addToast(err.message, 'error'); }
    finally { setLoading(false); }
  }

  async function handleCreate(e) {
    e.preventDefault(); setSubmitting(true);
    try {
      await agentApi.create(form);
      addToast('Agent created', 'success');
      setShowCreate(false); setForm({ name: '', email: '', department: '' }); loadAgents();
    } catch (err) { addToast(err.message, 'error'); }
    finally { setSubmitting(false); }
  }

  async function handleDelete(id) {
    try { await agentApi.delete(id); addToast('Agent deactivated', 'success'); loadAgents(); }
    catch (err) { addToast(err.message, 'error'); }
  }

  const inputCls = "w-full px-3.5 py-2.5 bg-bg-input border border-border rounded-lg text-text-primary text-sm outline-none focus:border-accent focus:ring-2 focus:ring-accent/15 transition-all";

  return (
    <div>
      <div className="flex items-center justify-between mb-7">
        <div>
          <h2 className="text-2xl font-bold tracking-tight">Agents</h2>
          <p className="text-sm text-text-secondary mt-1">Manage your support team</p>
        </div>
        <button onClick={() => setShowCreate(true)} className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-gradient-to-br from-accent to-accent-light text-white text-sm font-semibold hover:-translate-y-0.5 hover:shadow-lg hover:shadow-accent/40 transition-all">+ Add Agent</button>
      </div>

      {showCreate && (
        <div className="fixed inset-0 bg-bg-primary/85 backdrop-blur-sm flex items-center justify-center z-[1000] animate-fade-in" onClick={() => setShowCreate(false)}>
          <div className="bg-bg-card border border-border rounded-2xl p-8 w-full max-w-md shadow-2xl animate-slide-up" onClick={e => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-bold">Add New Agent</h3>
              <button onClick={() => setShowCreate(false)} className="w-8 h-8 rounded-lg bg-white/5 text-text-secondary hover:bg-white/10 hover:text-text-primary flex items-center justify-center transition-colors">✕</button>
            </div>
            <form onSubmit={handleCreate}>
              <div className="mb-5"><label className="block text-xs font-semibold text-text-secondary uppercase tracking-wide mb-1.5">Name</label><input className={inputCls} value={form.name} onChange={e => setForm(p => ({ ...p, name: e.target.value }))} required /></div>
              <div className="mb-5"><label className="block text-xs font-semibold text-text-secondary uppercase tracking-wide mb-1.5">Email</label><input className={inputCls} type="email" value={form.email} onChange={e => setForm(p => ({ ...p, email: e.target.value }))} required /></div>
              <div className="mb-6"><label className="block text-xs font-semibold text-text-secondary uppercase tracking-wide mb-1.5">Department</label><input className={inputCls} value={form.department} onChange={e => setForm(p => ({ ...p, department: e.target.value }))} /></div>
              <div className="flex gap-3 justify-end">
                <button type="button" onClick={() => setShowCreate(false)} className="px-5 py-2.5 rounded-lg border border-border text-sm font-semibold text-text-primary hover:bg-accent/10 transition-colors">Cancel</button>
                <button type="submit" disabled={submitting} className="px-5 py-2.5 rounded-lg bg-gradient-to-br from-accent to-accent-light text-white text-sm font-semibold hover:-translate-y-0.5 hover:shadow-lg hover:shadow-accent/40 transition-all disabled:opacity-50">{submitting ? 'Creating...' : 'Add Agent'}</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {loading ? <LoadingSpinner /> : agents.length === 0 ? (
        <EmptyState icon="👤" message="No agents yet. Add your first agent!" />
      ) : (
        <div className="bg-bg-card border border-border rounded-xl overflow-hidden">
          <table className="w-full border-collapse">
            <thead>
              <tr>
                {['Name', 'Email', 'Department', 'Status', 'Actions'].map(h => (
                  <th key={h} className="text-left px-5 py-3.5 text-[0.7rem] font-bold uppercase tracking-wider text-text-muted border-b border-border">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {agents.map(a => (
                <tr key={a.id} className="hover:bg-bg-card-hover transition-colors">
                  <td className="px-5 py-3.5 text-sm font-semibold">{a.name}</td>
                  <td className="px-5 py-3.5 text-sm text-text-secondary">{a.email}</td>
                  <td className="px-5 py-3.5 text-sm text-text-secondary">{a.department || '—'}</td>
                  <td className="px-5 py-3.5">
                    <span className={`inline-flex px-2.5 py-1 rounded-full text-[0.7rem] font-bold uppercase ${a.is_active ? 'bg-status-resolved/15 text-status-resolved' : 'bg-status-closed/15 text-status-closed'}`}>
                      {a.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </td>
                  <td className="px-5 py-3.5">
                    {a.is_active && (
                      <button onClick={() => handleDelete(a.id)} className="px-3 py-1.5 rounded-lg bg-priority-critical/15 text-priority-critical border border-priority-critical/30 text-xs font-semibold hover:bg-priority-critical/25 transition-colors">Deactivate</button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
