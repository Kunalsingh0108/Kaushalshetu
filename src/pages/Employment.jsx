import React, { useState, useEffect } from 'react';
import { employmentAPI } from '../services/api';
import { Loader2, Briefcase, CheckCircle, Clock } from 'lucide-react';

const statusColors = {
  ACTIVE: { bg: '#d4f5f2', color: '#0d7a6f', border: '#0d7a6f' },
  LEFT: { bg: '#ffe0df', color: '#b33030', border: '#b33030' },
  TERMINATED: { bg: '#ffe0df', color: '#b33030', border: '#b33030' },
  PENDING: { bg: '#fff3d1', color: '#8a6d00', border: '#8a6d00' },
  VERIFIED: { bg: '#d4f5f2', color: '#0d7a6f', border: '#0d7a6f' },
  REJECTED: { bg: '#ffe0df', color: '#b33030', border: '#b33030' },
};

export default function Employment() {
  const [data, setData] = useState({ items: [], total: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const response = await employmentAPI.list({ limit: 50 });
        setData(response.data);
      } catch (err) {
        setError('Failed to load employment data');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="text-center py-20">
        <Loader2 size={40} className="text-ink/30 mx-auto mb-4 animate-spin" />
        <p className="text-sm text-ink/50 font-dm">Loading employment data...</p>
      </div>
    );
  }

  const activeCount = (data.items || []).filter(e => e.employment_status === 'ACTIVE').length;
  const verifiedCount = (data.items || []).filter(e => e.verification_status === 'VERIFIED').length;

  return (
    <div>
      <div className="mb-6 sm:mb-10">
        <h1 className="font-bricolage font-extrabold text-[40px] leading-[1.1] text-ink mb-3">
          Employment Outcomes
        </h1>
        <p className="text-base text-ink/50 font-dm max-w-xl">
          Tracking placement, retention, and verification across all programmes.
          
        </p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 sm:gap-5 mb-6 sm:mb-10">
        {[
          { label: 'Total Records', value: data.total || 0, icon: Briefcase, color: '#12B3A4' },
          { label: 'Active Employees', value: activeCount, icon: CheckCircle, color: '#6B5BE6' },
          { label: 'Verified', value: verifiedCount, icon: CheckCircle, color: '#FFC531' },
        ].map((kpi, i) => {
          const Icon = kpi.icon;
          return (
            <div key={kpi.label} className="memphis-card p-5 animate-fade-in-up" style={{ animationDelay: `${i * 0.05}s` }}>
              <div className="flex items-center gap-3 mb-2">
                <div className="w-10 h-10 rounded-lg border-2 border-ink flex items-center justify-center" style={{ backgroundColor: `${kpi.color}20` }}>
                  <Icon size={20} style={{ color: kpi.color }} strokeWidth={2.5} />
                </div>
              </div>
              <div className="text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-1">{kpi.label}</div>
              <div className="font-bricolage text-[28px] font-extrabold text-ink">{kpi.value}</div>
            </div>
          );
        })}
      </div>

      {/* Employment Table */}
      <div className="memphis-card-static overflow-hidden">
        <div className="overflow-x-auto">
          <table className="memphis-table">
            <thead>
              <tr>
                <th>Trainee</th>
                <th>Employer</th>
                <th>Job Role</th>
                <th>Joining Date</th>
                <th>Type</th>
                <th>Status</th>
                <th>Verification</th>
              </tr>
            </thead>
            <tbody>
              {(data.items || []).map((emp) => (
                <tr key={emp.id}>
                  <td className="font-bold font-bricolage text-sm">{emp.trainee_code}</td>
                  <td className="font-dm">{emp.employer_name}</td>
                  <td className="font-dm">{emp.job_role || 'N/A'}</td>
                  <td className="font-dm text-sm">{emp.joining_date || 'N/A'}</td>
                  <td className="font-dm text-sm">{emp.employment_type || 'N/A'}</td>
                  <td>
                    <span className="memphis-chip text-[10px]" style={{
                      backgroundColor: statusColors[emp.employment_status]?.bg || '#d4f5f2',
                      color: statusColors[emp.employment_status]?.color || '#0d7a6f',
                      borderColor: statusColors[emp.employment_status]?.border || '#0d7a6f',
                    }}>
                      {emp.employment_status}
                    </span>
                  </td>
                  <td>
                    <span className="memphis-chip text-[10px]" style={{
                      backgroundColor: statusColors[emp.verification_status]?.bg || '#fff3d1',
                      color: statusColors[emp.verification_status]?.color || '#8a6d00',
                      borderColor: statusColors[emp.verification_status]?.border || '#8a6d00',
                    }}>
                      {emp.verification_status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
