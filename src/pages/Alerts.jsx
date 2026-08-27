import React, { useState, useEffect } from 'react';
import FilterBar from '../components/FilterBar';
import { alertsAPI } from '../services/api';
import { AlertTriangle, AlertCircle, CheckCircle, Eye, Loader2, XCircle } from 'lucide-react';

const severityConfig = {
  CRITICAL: { icon: AlertCircle, bg: '#ffe0df', color: '#b33030', border: '#b33030', label: 'CRITICAL' },
  ATTENTION: { icon: AlertTriangle, bg: '#fff3d1', color: '#8a6d00', border: '#8a6d00', label: 'ATTENTION' },
  MONITOR: { icon: Eye, bg: '#e3f2fd', color: '#1565c0', border: '#1565c0', label: 'MONITOR' },
  POSITIVE: { icon: CheckCircle, bg: '#d4f5f2', color: '#0d7a6f', border: '#0d7a6f', label: 'POSITIVE' },
};

export default function Alerts() {
  const [alerts, setAlerts] = useState({ items: [], total: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [severityFilter, setSeverityFilter] = useState('all');

  const filters = [
    { value: 'all', label: 'All' },
    { value: 'CRITICAL', label: 'Critical' },
    { value: 'ATTENTION', label: 'Attention' },
    { value: 'MONITOR', label: 'Monitor' },
    { value: 'POSITIVE', label: 'Positive' },
  ];

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const params = {};
        if (severityFilter !== 'all') params.severity = severityFilter;
        const response = await alertsAPI.list(params);
        setAlerts(response.data);
      } catch (err) {
        setError('Failed to load alerts');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [severityFilter]);

  if (loading) {
    return (
      <div className="max-w-[1400px] mx-auto text-center py-20">
        <Loader2 size={40} className="text-ink/30 mx-auto mb-4 animate-spin" />
        <p className="text-sm text-ink/50 font-dm">Loading alerts...</p>
      </div>
    );
  }

  return (
    <div className="max-w-[1400px] mx-auto">
      <div className="mb-6 sm:mb-10">
        <h1 className="font-bricolage font-extrabold text-[40px] leading-[1.1] text-ink mb-3">
          Things worth your attention
        </h1>
        <p className="text-base text-ink/50 font-dm max-w-xl">
          Automated alerts from AI monitoring across programmes and regions.
        </p>
      </div>

      <div className="mb-5">
        <FilterBar
          filters={filters}
          activeFilters={[severityFilter]}
          onFilterChange={(v) => setSeverityFilter(v)}
        />
      </div>

      <div className="space-y-4">
        {(alerts.items || []).map((alert, i) => {
          const config = severityConfig[alert.severity] || severityConfig.MONITOR;
          const Icon = config.icon;
          return (
            <div
              key={alert.id || i}
              className="memphis-card-sm overflow-hidden animate-fade-in-up"
              style={{ animationDelay: `${i * 0.06}s` }}
            >
              <div className="flex items-stretch">
                <div className="w-2 flex-shrink-0" style={{ backgroundColor: config.border }} />
                <div className="flex-1 p-5">
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex items-start gap-3">
                      <div className="w-10 h-10 rounded-xl border-2 border-ink flex items-center justify-center flex-shrink-0" style={{ backgroundColor: config.bg }}>
                        <Icon size={18} style={{ color: config.border }} strokeWidth={2.5} />
                      </div>
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <span className="memphis-chip text-[10px]" style={{ backgroundColor: config.bg, color: config.color, borderColor: config.border }}>
                            {config.label}
                          </span>
                          {alert.programme_name && (
                            <span className="text-xs font-dm text-ink/40">{alert.programme_name}</span>
                          )}
                        </div>
                        <h3 className="font-bricolage font-extrabold text-lg text-ink mb-1">{alert.title}</h3>
                        <p className="text-sm text-ink/60 font-dm">{alert.description}</p>
                      </div>
                    </div>
                    <div className="flex flex-col items-end flex-shrink-0">
                      <div className="font-bricolage font-extrabold text-2xl" style={{ color: config.border }}>
                        {alert.metric_value}
                      </div>
                      <div className="text-[10px] font-bold uppercase text-ink/40 font-dm">{alert.metric_label}</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          );
        })}

        {(!alerts.items || alerts.items.length === 0) && (
          <div className="text-center py-12">
            <CheckCircle size={40} className="text-teal mx-auto mb-4" />
            <p className="text-sm text-ink/50 font-dm">No alerts found</p>
          </div>
        )}
      </div>
    </div>
  );
}
