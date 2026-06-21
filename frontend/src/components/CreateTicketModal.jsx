import { useState } from 'react';
import { ticketApi } from '../api';

const PRIORITIES = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'];
const CATEGORIES = ['BILLING', 'TECHNICAL', 'GENERAL', 'ACCOUNT', 'BUG_REPORT', 'FEATURE_REQUEST'];

export default function CreateTicketModal({ onClose, onCreated, addToast }) {
  const [form, setForm] = useState({
    customer_name: '', customer_email: '', subject: '',
    description: '', priority: 'MEDIUM', category: 'GENERAL',
  });
  const [submitting, setSubmitting] = useState(false);

  function handleChange(e) { setForm(p => ({ ...p, [e.target.name]: e.target.value })); }

  async function handleSubmit(e) {
    e.preventDefault();
    setSubmitting(true);
    try {
      await ticketApi.create(form);
      addToast('Ticket created! AI processing queued.', 'success');
      onCreated(); onClose();
    } catch (err) { addToast(err.message, 'error'); }
    finally { setSubmitting(false); }
  }

  const inputCls = "w-full px-3.5 py-2.5 bg-bg-input border border-border rounded-lg text-text-primary text-sm outline-none focus:border-accent focus:ring-2 focus:ring-accent/15 transition-all";

  return (
    <div className="fixed inset-0 bg-bg-primary/85 backdrop-blur-sm flex items-center justify-center z-[1000] animate-fade-in" onClick={onClose}>
      <div className="bg-bg-card border border-border rounded-2xl p-8 w-full max-w-[560px] max-h-[90vh] overflow-y-auto shadow-2xl animate-slide-up" onClick={e => e.stopPropagation()}>
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-xl font-bold">Create New Ticket</h3>
          <button onClick={onClose} className="w-8 h-8 rounded-lg bg-white/5 text-text-secondary hover:bg-white/10 hover:text-text-primary flex items-center justify-center transition-colors text-lg">✕</button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="grid grid-cols-2 gap-4 mb-5">
            <div>
              <label className="block text-xs font-semibold text-text-secondary uppercase tracking-wide mb-1.5">Customer Name</label>
              <input className={inputCls} name="customer_name" value={form.customer_name} onChange={handleChange} placeholder="Jane Doe" required />
            </div>
            <div>
              <label className="block text-xs font-semibold text-text-secondary uppercase tracking-wide mb-1.5">Customer Email</label>
              <input className={inputCls} type="email" name="customer_email" value={form.customer_email} onChange={handleChange} placeholder="jane@example.com" required />
            </div>
          </div>

          <div className="mb-5">
            <label className="block text-xs font-semibold text-text-secondary uppercase tracking-wide mb-1.5">Subject</label>
            <input className={inputCls} name="subject" value={form.subject} onChange={handleChange} placeholder="Brief description of the issue" required />
          </div>

          <div className="mb-5">
            <label className="block text-xs font-semibold text-text-secondary uppercase tracking-wide mb-1.5">Description</label>
            <textarea className={`${inputCls} min-h-[120px] resize-y`} name="description" value={form.description} onChange={handleChange} placeholder="Detailed description..." required />
          </div>

          <div className="grid grid-cols-2 gap-4 mb-6">
            <div>
              <label className="block text-xs font-semibold text-text-secondary uppercase tracking-wide mb-1.5">Priority</label>
              <select className={`${inputCls} appearance-none`} name="priority" value={form.priority} onChange={handleChange}>
                {PRIORITIES.map(p => <option key={p} value={p}>{p}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-text-secondary uppercase tracking-wide mb-1.5">Category</label>
              <select className={`${inputCls} appearance-none`} name="category" value={form.category} onChange={handleChange}>
                {CATEGORIES.map(c => <option key={c} value={c}>{c.replace('_', ' ')}</option>)}
              </select>
            </div>
          </div>

          <div className="flex gap-3 justify-end">
            <button type="button" onClick={onClose} className="px-5 py-2.5 rounded-lg border border-border text-sm font-semibold text-text-primary hover:bg-accent/10 transition-colors">Cancel</button>
            <button type="submit" disabled={submitting} className="px-5 py-2.5 rounded-lg bg-gradient-to-br from-accent to-accent-light text-white text-sm font-semibold hover:-translate-y-0.5 hover:shadow-lg hover:shadow-accent/40 transition-all disabled:opacity-50">
              {submitting ? 'Creating...' : 'Create Ticket'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
