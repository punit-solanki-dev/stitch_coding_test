import { useParams, useNavigate } from 'react-router-dom';
import TicketDetail from '../components/TicketDetail';

export default function TicketDetailPage({ addToast }) {
  const { id } = useParams();
  const navigate = useNavigate();

  return (
    <TicketDetail
      ticketId={id}
      onBack={() => navigate('/dashboard')}
      addToast={addToast}
      onRefresh={() => {}}
    />
  );
}
