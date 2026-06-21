import { useEffect } from 'react';
import { Routes, Route, Navigate, useNavigate, useLocation } from 'react-router-dom';
import { useToast, ToastContainer } from './components/Common';
import DashboardPage from './pages/DashboardPage';
import TicketDetailPage from './pages/TicketDetailPage';
import AgentsPage from './pages/AgentsPage';

export default function App() {
  const { toasts, addToast } = useToast();
  const navigate = useNavigate();
  const location = useLocation();

  // Setup real-time WebSocket connection to backend
  useEffect(() => {
    let ws;
    let reconnectTimeout;
    let isCleanedUp = false;

    function connect() {
      if (isCleanedUp) return;
      // Connect to the FastAPI WebSocket server
      ws = new WebSocket('ws://localhost:8080/api/v1/ws');

      ws.onopen = () => {
        if (isCleanedUp) return;
        console.log('Successfully connected to WebSocket server');
      };

      ws.onmessage = (event) => {
        if (isCleanedUp) return;
        try {
          const payload = JSON.parse(event.data);
          
          if (payload.event === 'AI_PROCESSING_STARTED') {
            // Show toast for processing start
            addToast(`AI processing started for ticket: "${payload.data.subject}" ⚙️`, 'info');
            // Dispatch custom event to notify components
            window.dispatchEvent(new CustomEvent('ticket_ai_started', { detail: payload }));
          } 
          
          else if (payload.event === 'AI_PROCESSED') {
            // Show toast for completion
            addToast(`AI analysis completed! ✨`, 'success');
            // Dispatch custom event to notify components
            window.dispatchEvent(new CustomEvent('ticket_ai_processed', {
              detail: {
                ticket_id: payload.ticket_id,
                data: payload.data
              }
            }));
          }
        } catch (err) {
          console.error('Failed to parse WebSocket message:', err);
        }
      };

      ws.onclose = () => {
        if (isCleanedUp) return;
        console.log('WebSocket connection closed. Retrying reconnect in 3s...');
        reconnectTimeout = setTimeout(connect, 3000);
      };

      ws.onerror = (err) => {
        console.error('WebSocket connection error:', err);
        if (ws) {
          ws.close();
        }
      };
    }

    connect();

    return () => {
      isCleanedUp = true;
      if (ws) {
        ws.close();
      }
      if (reconnectTimeout) {
        clearTimeout(reconnectTimeout);
      }
    };
  }, [addToast]);

  const navItems = [
    { path: '/dashboard', icon: '🎫', label: 'Tickets' },
    { path: '/agents',    icon: '👤', label: 'Agents' },
  ];

  // Helper to check if a navigation path is active
  const isActive = (path) => {
    if (path === '/dashboard') {
      return location.pathname === '/dashboard' || location.pathname.startsWith('/tickets/');
    }
    return location.pathname === path;
  };

  return (
    <div className="flex min-h-screen">
      <ToastContainer toasts={toasts} />

      {/* Sidebar */}
      <aside className="w-[260px] bg-bg-secondary border-r border-border p-6 flex flex-col fixed top-0 left-0 bottom-0 z-50">
        <div className="flex items-center gap-3 px-3 mb-8">
          <div className="w-9 h-9 bg-gradient-to-br from-accent to-accent-light rounded-lg flex items-center justify-center text-lg">🎧</div>
          <h1 className="text-[1.05rem] font-bold bg-gradient-to-r from-accent to-accent-light bg-clip-text text-transparent">SupportDesk</h1>
        </div>

        <nav className="flex flex-col gap-1 flex-1">
          {navItems.map(item => (
            <button key={item.path} onClick={() => navigate(item.path)}
              className={`flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-medium transition-all w-full text-left cursor-pointer ${
                isActive(item.path)
                  ? 'bg-accent/15 text-accent font-semibold'
                  : 'text-text-secondary hover:bg-accent/10 hover:text-text-primary'
              }`}>
              <span className="text-base w-6 text-center">{item.icon}</span>
              <span>{item.label}</span>
            </button>
          ))}
        </nav>

        <div className="pt-4 border-t border-border">
          <a href="http://localhost:8080/api/v1/docs" target="_blank" rel="noreferrer"
            className="flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-medium text-text-secondary hover:bg-accent/10 hover:text-text-primary transition-all">
            <span className="text-base w-6 text-center">📖</span>
            <span>API Docs</span>
          </a>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 ml-[260px] p-8">
        <Routes>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<DashboardPage addToast={addToast} />} />
          <Route path="/tickets/:id" element={<TicketDetailPage addToast={addToast} />} />
          <Route path="/agents" element={<AgentsPage addToast={addToast} />} />
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </main>
    </div>
  );
}
