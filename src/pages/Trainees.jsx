import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import DataTable from '../components/DataTable';
import FilterBar from '../components/FilterBar';
import { traineesAPI } from '../services/api';
import { Loader2, AlertTriangle } from 'lucide-react';

const statusColors = {
  EMPLOYED: { bg: '#d4f5f2', color: '#0d7a6f', border: '#0d7a6f' },
  TRAINING: { bg: '#e3f2fd', color: '#1565c0', border: '#1565c0' },
  CERTIFIED: { bg: '#f3e5f5', color: '#7b1fa2', border: '#7b1fa2' },
  COMPLETED: { bg: '#fff3d1', color: '#8a6d00', border: '#8a6d00' },
  SEARCHING: { bg: '#fff3d1', color: '#8a6d00', border: '#8a6d00' },
  ENROLLED: { bg: '#e3f2fd', color: '#1565c0', border: '#1565c0' },
};

export default function Trainees() {
  const [trainees, setTrainees] = useState({ items: [], total: 0, page: 1, total_pages: 1 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [statusFilter, setStatusFilter] = useState('all');
  const [page, setPage] = useState(1);
  const navigate = useNavigate();

  const filters = [
    { value: 'all', label: 'All' },
    { value: 'EMPLOYED', label: 'Employed' },
    { value: 'TRAINING', label: 'Training' },
    { value: 'CERTIFIED', label: 'Certified' },
    { value: 'COMPLETED', label: 'Completed' },
  ];

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const params = { page, limit: 20 };
        if (statusFilter !== 'all') params.status = statusFilter;
        const response = await traineesAPI.list(params);
        setTrainees(response.data);
      } catch (err) {
        setError('Failed to load trainees');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [statusFilter, page]);

  const columns = [
    {
      key: 'trainee_code', label: 'ID',
      render: (v) => <span className="font-bold font-bricolage text-sm">{v}</span>,
    },
    { key: 'programme_name', label: 'Programme' },
    { key: 'district_name', label: 'District' },
    {
      key: 'status', label: 'Status',
      render: (v) => {
        const c = statusColors[v] || statusColors.ENROLLED;
        return (
          <span className="memphis-chip text-[10px]" style={{ backgroundColor: c.bg, color: c.color, borderColor: c.border }}>
            {v}
          </span>
        );
      },
    },
    {
      key: 'attendance', label: 'Attendance',
      render: (v) => (
        <div className="flex items-center gap-2">
          <div className="w-16 h-2 border border-ink/30 overflow-hidden">
            <div className="h-full bg-teal" style={{ width: `${v || 0}%` }} />
          </div>
          <span className="font-bricolage text-xs font-bold">{v || 0}%</span>
        </div>
      ),
    },
    {
      key: 'assessment', label: 'Assessment',
      render: (v) => <span className="font-bricolage font-bold">{v || 0}%</span>,
    },
  ];

  if (loading) {
    return (
      <div className="text-center py-20">
        <Loader2 size={40} className="text-ink/30 mx-auto mb-4 animate-spin" />
        <p className="text-sm text-ink/50 font-dm">Loading trainees...</p>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-10">
        <h1 className="font-bricolage font-extrabold text-[40px] leading-[1.1] text-ink mb-3">
          Trainee Registry
        </h1>
        <p className="text-base text-ink/50 font-dm max-w-xl">
          Individual trainee tracking and employment journey monitoring.
          
        </p>
      </div>

      <div className="mb-5">
        <FilterBar
          filters={filters}
          activeFilters={[statusFilter]}
          onFilterChange={(v) => { setStatusFilter(v); setPage(1); }}
        />
      </div>

      <DataTable
        columns={columns}
        data={trainees.items || []}
        onRowClick={(row) => navigate(`/trainees/${row.id}`)}
      />

      {/* Pagination */}
      {trainees.total_pages > 1 && (
        <div className="flex items-center justify-between mt-4">
          <span className="text-sm font-dm text-ink/50">
            Page {trainees.page} of {trainees.total_pages} ({trainees.total} total)
          </span>
          <div className="flex gap-2">
            <button
              className="memphis-btn btn-secondary text-xs"
              onClick={() => setPage(p => Math.max(1, p - 1))}
              disabled={page <= 1}
            >
              Previous
            </button>
            <button
              className="memphis-btn btn-secondary text-xs"
              onClick={() => setPage(p => Math.min(trainees.total_pages, p + 1))}
              disabled={page >= trainees.total_pages}
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
