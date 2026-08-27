import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { trainerAPI } from '../services/api';
import { Loader2, AlertCircle, CheckCircle, Clock, XCircle } from 'lucide-react';

const statusConfig = {
  PENDING: { bg: '#fff3d1', color: '#8a6d00', border: '#8a6d00', icon: Clock },
  COMPLETED: { bg: '#d4f5f2', color: '#0d7a6f', border: '#0d7a6f', icon: CheckCircle },
  CANCELLED: { bg: '#ffe0df', color: '#b33030', border: '#b33030', icon: XCircle },
  EXPIRED: { bg: '#ffe0df', color: '#b33030', border: '#b33030', icon: AlertCircle },
};

export default function TrainerFeedbackRequests() {
  const navigate = useNavigate();
  const [requests, setRequests] = useState({ items: [], total: 0 });
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const params = { page: 1, limit: 50 };
        if (filter !== 'all') params.status = filter;
        const res = await trainerAPI.getFeedbackRequests(params);
        setRequests(res.data);
      } catch (err) {
        console.error('Failed to load feedback requests');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [filter]);

  if (loading) {
    return (
      <div className="text-center py-20">
        <Loader2 size={40} className="text-ink/30 mx-auto mb-4 animate-spin" />
        <p className="text-sm text-ink/50 font-dm">Loading feedback requests...</p>
      </div>
    );
  }

  const pending = requests.items.filter(r => r.status === 'PENDING').length;
  const completed = requests.items.filter(r => r.status === 'COMPLETED').length;

  return (
    <div>
      <div className="mb-6 sm:mb-10">
        <h1 className="font-bricolage font-extrabold text-2xl sm:text-3xl text-ink mb-2">
          Feedback Requests
        </h1>
        <p className="text-sm text-ink/50 font-dm">Track employer feedback requests you've sent</p>
      </div>

      {/* Summary */}
      <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 mb-6">
        <div className="memphis-card p-4 text-center">
          <div className="font-bricolage font-extrabold text-2xl text-mustard">{pending}</div>
          <div className="text-[10px] font-bold uppercase text-ink/40 font-dm">Pending</div>
        </div>
        <div className="memphis-card p-4 text-center">
          <div className="font-bricolage font-extrabold text-2xl text-teal">{completed}</div>
          <div className="text-[10px] font-bold uppercase text-ink/40 font-dm">Completed</div>
        </div>
        <div className="memphis-card p-4 text-center">
          <div className="font-bricolage font-extrabold text-2xl text-ink">{requests.total}</div>
          <div className="text-[10px] font-bold uppercase text-ink/40 font-dm">Total</div>
        </div>
      </div>

      {/* Filters */}
      <div className="flex gap-2 mb-6 flex-wrap">
        {['all', 'PENDING', 'COMPLETED', 'CANCELLED'].map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`memphis-chip text-xs cursor-pointer ${
              filter === f ? 'bg-ink text-white border-ink' : 'bg-white text-ink'
            }`}
            style={filter !== f ? { boxShadow: '2px 2px 0 #17140D' } : {}}
          >
            {f === 'all' ? 'All' : f}
          </button>
        ))}
      </div>

      {/* Requests List */}
      <div className="space-y-3">
        {requests.items.length === 0 ? (
          <div className="memphis-card-static p-8 text-center">
            <p className="text-sm text-ink/40 font-dm">No feedback requests found</p>
          </div>
        ) : (
          requests.items.map((req) => {
            const sc = statusConfig[req.status] || statusConfig.PENDING;
            const StatusIcon = sc.icon;
            return (
              <div
                key={req.id}
                className="memphis-card-static p-4 flex flex-col sm:flex-row sm:items-center gap-3"
              >
                <div className="flex items-center gap-3 flex-1">
                  <div className="w-10 h-10 rounded-lg border-2 border-ink flex items-center justify-center flex-shrink-0" style={{ backgroundColor: sc.bg }}>
                    <StatusIcon size={16} style={{ color: sc.color }} />
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="font-bricolage font-bold text-sm text-ink">{req.trainee_code}</span>
                      <span className="text-xs text-ink/30 font-dm">→</span>
                      <span className="text-sm text-ink/60 font-dm truncate">{req.employer_name}</span>
                    </div>
                    <div className="text-xs text-ink/40 font-dm">
                      {req.feedback_type?.replace('_', ' ')} • {req.job_role || 'N/A'}
                      {req.due_date && ` • Due ${new Date(req.due_date).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })}`}
                    </div>
                  </div>
                </div>
                <span className="memphis-chip text-[10px] self-start" style={{ backgroundColor: sc.bg, color: sc.color, borderColor: sc.border }}>
                  {req.status}
                </span>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
