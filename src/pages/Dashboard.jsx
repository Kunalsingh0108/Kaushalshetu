import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import KPICard from '../components/KPICard';
import { useAuth } from '../context/AuthContext';
import { dashboardAPI } from '../services/api';
import { ArrowRight, MapPin, AlertTriangle, Lightbulb, Loader2 } from 'lucide-react';

export default function Dashboard() {
  const navigate = useNavigate();
  const { userRole, isAuthenticated } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!isAuthenticated) return;
    const fetchData = async () => {
      setLoading(true);
      try {
        let response;
        switch (userRole) {
          case 'SUPER_ADMIN':
          case 'STATE_ADMIN':
            response = await dashboardAPI.getState();
            break;
          case 'DISTRICT_ADMIN':
            response = await dashboardAPI.getDistrict();
            break;
          case 'TRAINER':
            response = await dashboardAPI.getTrainer();
            break;
          case 'EMPLOYER':
            response = await dashboardAPI.getEmployer();
            break;
          default:
            response = await dashboardAPI.getState();
        }
        setData(response.data);
      } catch (err) {
        setError(err.response?.data?.detail || 'Failed to load dashboard data');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [userRole, isAuthenticated]);

  if (loading) {
    return (
      <div className="text-center py-20">
        <Loader2 size={40} className="text-ink/30 mx-auto mb-4 animate-spin" />
        <p className="text-sm text-ink/50 font-dm">Loading dashboard data...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center py-20">
        <div className="w-16 h-16 mx-auto mb-4 bg-coral/10 rounded-2xl border-3 border-ink flex items-center justify-center">
          <AlertTriangle size={28} className="text-coral" />
        </div>
        <h2 className="font-bricolage font-extrabold text-xl sm:text-2xl text-ink mb-2">Unable to load dashboard</h2>
        <p className="text-ink/50 font-dm text-sm">{error}</p>
      </div>
    );
  }

  if (!data) return null;

  const isStateLevel = userRole === 'SUPER_ADMIN' || userRole === 'STATE_ADMIN';

  const kpiData = isStateLevel ? [
    { label: 'Total Trainees', value: (data.total_trainees || 0).toLocaleString(), icon: 'users', color: '#12B3A4' },
    { label: 'Completion Rate', value: `${data.completion_rate || 0}%`, icon: 'shield-check', color: '#FFC531' },
    { label: 'Certification Rate', value: `${data.certification_rate || 0}%`, icon: 'shield-check', color: '#6B5BE6' },
    { label: 'Placement Rate', value: `${data.placement_rate || 0}%`, icon: 'briefcase', color: '#FF5B57' },
    { label: 'Median Time to Job', value: `${Math.round(data.median_time_to_job || 0)} days`, icon: 'clock', color: '#FFC531' },
    { label: '180-Day Retention', value: `${data.retention_180_day || 0}%`, icon: 'shield-check', color: '#3AA0FF' },
  ] : userRole === 'TRAINER' ? [
    { label: 'Total Trainees', value: (data.total_trainees || 0).toLocaleString(), icon: 'users', color: '#12B3A4' },
    { label: 'In Training', value: (data.training || 0).toLocaleString(), icon: 'users', color: '#3AA0FF' },
    { label: 'Completed', value: (data.completed || 0).toLocaleString(), icon: 'shield-check', color: '#12B3A4' },
    { label: 'Certified', value: (data.certified || 0).toLocaleString(), icon: 'shield-check', color: '#6B5BE6' },
    { label: 'Avg Attendance', value: `${data.avg_attendance || 0}%`, icon: 'shield-check', color: '#FFC531' },
  ] : [
    { label: 'Total Employees', value: (data.total_employees || 0).toLocaleString(), icon: 'users', color: '#12B3A4' },
    { label: 'Active Employees', value: (data.active_employees || 0).toLocaleString(), icon: 'briefcase', color: '#FF5B57' },
    { label: 'Pending Feedback', value: (data.pending_feedback || 0).toLocaleString(), icon: 'shield-check', color: '#FFC531' },
  ];

  return (
    <div className="">
      {/* Demo banner */}

      {/* Hero Section */}
      <div className="mb-8 sm:mb-12">
        <h1 className="font-bricolage font-extrabold text-2xl sm:text-3xl lg:text-[40px] leading-[1.1] text-ink mb-2 sm:mb-3 max-w-2xl">
          {isStateLevel ? (
            <>Skill-to-Employment Intelligence</>
          ) : userRole === 'TRAINER' ? (
            <>Training Operations</>
          ) : (
            <>Employment Dashboard</>
          )}
        </h1>
        <p className="text-sm sm:text-base text-ink/50 font-dm max-w-xl leading-relaxed">
          {isStateLevel
            ? 'Track the journey from skill development to relevant, sustainable employment.'
            : userRole === 'TRAINER'
            ? 'Manage your assigned programmes and track trainee progress.'
            : 'Monitor employment outcomes and provide feedback.'}
        </p>
      </div>

      {/* KPI Cards - responsive grid */}
      <div className={`grid gap-3 sm:gap-5 mb-8 sm:mb-14 ${
        kpiData.length <= 3
          ? 'grid-cols-1 sm:grid-cols-3'
          : kpiData.length <= 5
          ? 'grid-cols-2 sm:grid-cols-3 lg:grid-cols-5'
          : 'grid-cols-2 sm:grid-cols-3 lg:grid-cols-6'
      }`}>
        {kpiData.map((kpi, i) => (
          <KPICard key={kpi.label} {...kpi} delay={i * 0.05} />
        ))}
      </div>

      {/* State-level: Programme comparison + Alerts */}
      {isStateLevel && data.programmes && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 sm:gap-8 mb-8 sm:mb-14">
          {/* Programme Performance */}
          <div className="memphis-card-static p-4 sm:p-6">
            <h3 className="font-bricolage font-extrabold text-lg sm:text-xl text-ink mb-1">
              Programme Performance
            </h3>
            <p className="text-xs sm:text-sm text-ink/50 font-dm mb-4 sm:mb-5">
              Placement rates across programmes
            </p>
            <div className="space-y-2 sm:space-y-3">
              {(data.programmes || []).slice(0, 8).map((p) => (
                <div
                  key={p.id}
                  className="flex items-center justify-between p-2 sm:p-3 bg-white border-2 border-ink rounded-xl cursor-pointer hover:translate-x-[1px] hover:translate-y-[1px] transition-all"
                  style={{ boxShadow: '3px 3px 0 #17140D' }}
                  onClick={() => navigate(`/programmes/${p.id}`)}
                >
                  <div className="flex-1 min-w-0 mr-2">
                    <div className="font-bold font-dm text-xs sm:text-sm text-ink truncate">{p.name}</div>
                    <div className="text-[9px] sm:text-[10px] text-ink/40 font-dm">{p.total_trainees} trainees</div>
                  </div>
                  <div className="flex items-center gap-2 sm:gap-3 flex-shrink-0">
                    <div className="w-16 sm:w-24 h-3 sm:h-4 border-2 border-ink overflow-hidden bg-white">
                      <div
                        className="h-full"
                        style={{
                          width: `${p.placement_rate}%`,
                          backgroundColor: p.placement_rate >= 70 ? '#12B3A4' : p.placement_rate >= 50 ? '#FFC531' : '#FF5B57',
                        }}
                      />
                    </div>
                    <span className="font-bricolage font-extrabold text-xs sm:text-sm text-ink w-10 text-right">
                      {p.placement_rate}%
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Alerts & Recommendations */}
          <div className="memphis-card-static p-4 sm:p-6">
            <h3 className="font-bricolage font-extrabold text-lg sm:text-xl text-ink mb-1">
              Alerts & Actions
            </h3>
            <p className="text-xs sm:text-sm text-ink/50 font-dm mb-4 sm:mb-5">
              Items requiring attention
            </p>
            <div className="space-y-2 sm:space-y-3">
              {(data.alerts || []).slice(0, 5).map((alert, i) => (
                <div
                  key={alert.id || i}
                  className="p-2 sm:p-3 bg-white border-2 border-ink rounded-xl"
                  style={{ boxShadow: '3px 3px 0 #17140D' }}
                >
                  <div className="flex items-center gap-2 mb-1">
                    <span className={`memphis-chip text-[9px] sm:text-[10px] ${
                      alert.severity === 'CRITICAL' ? 'chip-critical' :
                      alert.severity === 'ATTENTION' ? 'chip-attention' : 'chip-healthy'
                    }`}>
                      {alert.severity}
                    </span>
                    {alert.metric_value && (
                      <span className="font-bricolage font-bold text-xs sm:text-sm text-ink">{alert.metric_value}</span>
                    )}
                  </div>
                  <p className="text-xs sm:text-sm font-dm text-ink font-bold line-clamp-2">{alert.title}</p>
                </div>
              ))}
              <button
                className="memphis-btn btn-secondary w-full justify-center text-xs"
                onClick={() => navigate('/alerts')}
              >
                View all alerts <ArrowRight size={14} />
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Recommendations */}
      {isStateLevel && data.recommendations && data.recommendations.length > 0 && (
        <div className="mb-8 sm:mb-14">
          <div className="memphis-card-static p-4 sm:p-6">
            <div className="flex items-center gap-2 mb-3 sm:mb-4">
              <Lightbulb size={18} className="text-mustard" />
              <h3 className="font-bricolage font-extrabold text-lg sm:text-xl text-ink">Recommendations</h3>
            </div>
            <div className="space-y-2 sm:space-y-3">
              {data.recommendations.slice(0, 3).map((rec, i) => (
                <div
                  key={rec.id || i}
                  className="p-3 sm:p-4 bg-white border-2 border-ink rounded-xl"
                  style={{ boxShadow: '3px 3px 0 #17140D' }}
                >
                  <div className="flex items-center gap-2 mb-2">
                    <span className={`memphis-chip text-[9px] sm:text-[10px] ${
                      rec.priority === 'HIGH' ? 'chip-critical' :
                      rec.priority === 'MEDIUM' ? 'chip-attention' : 'chip-healthy'
                    }`}>
                      {rec.priority}
                    </span>
                    <span className="font-bold font-dm text-xs sm:text-sm text-ink">{rec.title}</span>
                  </div>
                  {rec.recommendation && (
                    <p className="text-[11px] sm:text-xs text-ink/60 font-dm">{rec.recommendation}</p>
                  )}
                  {rec.impact && (
                    <p className="text-[11px] sm:text-xs text-teal font-dm mt-1">Expected impact: {rec.impact}</p>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Skill Gaps */}
      {data.skill_gaps && data.skill_gaps.length > 0 && (
        <div className="memphis-card-static p-4 sm:p-6 mb-8 sm:mb-14">
          <div className="flex items-center justify-between mb-3 sm:mb-4">
            <div>
              <h3 className="font-bricolage font-extrabold text-lg sm:text-xl text-ink">Top Skill Gaps</h3>
              <p className="text-xs sm:text-sm text-ink/50 font-dm">Skills with highest demand-supply mismatch</p>
            </div>
            <button
              className="memphis-btn btn-secondary text-[10px] sm:text-xs"
              onClick={() => navigate('/skill-gaps')}
            >
              View all <ArrowRight size={12} />
            </button>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 sm:gap-4">
            {data.skill_gaps.slice(0, 6).map((gap, i) => (
              <div
                key={i}
                className="p-3 sm:p-4 bg-white border-2 border-ink rounded-xl"
                style={{ boxShadow: '3px 3px 0 #17140D' }}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="font-bricolage font-bold text-xs sm:text-sm text-ink">{gap.skill}</span>
                  <span className={`memphis-chip text-[9px] sm:text-[10px] ${
                    gap.gap_level === 'HIGH' ? 'chip-critical' :
                    gap.gap_level === 'MEDIUM' ? 'chip-attention' : 'chip-healthy'
                  }`}>
                    {gap.gap_level}
                  </span>
                </div>
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-[9px] sm:text-[10px] font-bold uppercase text-ink/40 font-dm w-12 sm:w-16">Training</span>
                  <div className="flex-1 h-2 sm:h-3 border-2 border-ink overflow-hidden bg-cream">
                    <div className="h-full bg-teal" style={{ width: `${gap.training_coverage || 0}%` }} />
                  </div>
                  <span className="font-bricolage font-bold text-[9px] sm:text-[10px] text-ink w-6 sm:w-8 text-right">{Math.round(gap.training_coverage || 0)}%</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-[9px] sm:text-[10px] font-bold uppercase text-ink/40 font-dm w-12 sm:w-16">Demand</span>
                  <div className="flex-1 h-2 sm:h-3 border-2 border-ink overflow-hidden bg-cream">
                    <div className="h-full bg-violet" style={{ width: `${gap.market_demand || 0}%` }} />
                  </div>
                  <span className="font-bricolage font-bold text-[9px] sm:text-[10px] text-ink w-6 sm:w-8 text-right">{Math.round(gap.market_demand || 0)}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* District Comparison */}
      {isStateLevel && data.districts && data.districts.length > 0 && (
        <div className="memphis-card-static p-4 sm:p-6 mb-8 sm:mb-14">
          <h3 className="font-bricolage font-extrabold text-lg sm:text-xl text-ink mb-3 sm:mb-4">
            District Comparison
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 sm:gap-3">
            {data.districts.slice(0, 10).map((d, i) => (
              <div key={d.id || i} className="flex items-center gap-2 sm:gap-3">
                <MapPin size={12} className="text-ink/30 flex-shrink-0 sm:hidden" />
                <MapPin size={14} className="text-ink/30 flex-shrink-0 hidden sm:block" />
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-xs sm:text-sm font-dm font-bold text-ink">{d.name}</span>
                    <span className="font-bricolage font-bold text-xs sm:text-sm text-ink">{d.placement_rate}%</span>
                  </div>
                  <div className="w-full h-2 sm:h-3 border-2 border-ink overflow-hidden bg-white">
                    <div
                      className="h-full"
                      style={{
                        width: `${d.placement_rate}%`,
                        backgroundColor: d.placement_rate >= 70 ? '#12B3A4' : d.placement_rate >= 50 ? '#FFC531' : '#FF5B57',
                      }}
                    />
                  </div>
                  <div className="text-[9px] sm:text-[10px] text-ink/40 font-dm mt-0.5">
                    {d.total_trainees} trainees
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Trainer view */}
      {userRole === 'TRAINER' && (
        <div className="space-y-6">
          <div className="memphis-card-static p-4 sm:p-6">
            <h3 className="font-bricolage font-extrabold text-lg sm:text-xl text-ink mb-3 sm:mb-4">
              Pending Items
            </h3>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 sm:gap-4">
              <div className="p-3 sm:p-4 bg-white border-2 border-ink rounded-xl text-center" style={{ boxShadow: '3px 3px 0 #17140D' }}>
                <div className="font-bricolage font-extrabold text-2xl sm:text-3xl text-coral mb-1">{data.pending_assessments || 0}</div>
                <div className="text-[10px] sm:text-xs font-bold uppercase text-ink/40 font-dm">Pending Assessments</div>
              </div>
              <div className="p-3 sm:p-4 bg-white border-2 border-ink rounded-xl text-center" style={{ boxShadow: '3px 3px 0 #17140D' }}>
                <div className="font-bricolage font-extrabold text-2xl sm:text-3xl text-teal mb-1">{data.completed || 0}</div>
                <div className="text-[10px] sm:text-xs font-bold uppercase text-ink/40 font-dm">Completed</div>
              </div>
              <div className="p-3 sm:p-4 bg-white border-2 border-ink rounded-xl text-center" style={{ boxShadow: '3px 3px 0 #17140D' }}>
                <div className="font-bricolage font-extrabold text-2xl sm:text-3xl text-violet mb-1">{data.certified || 0}</div>
                <div className="text-[10px] sm:text-xs font-bold uppercase text-ink/40 font-dm">Certified</div>
              </div>
              <div className="p-3 sm:p-4 bg-white border-2 border-ink rounded-xl text-center" style={{ boxShadow: '3px 3px 0 #17140D' }}>
                <div className="font-bricolage font-extrabold text-2xl sm:text-3xl text-mustard mb-1">{data.pending_feedback || 0}</div>
                <div className="text-[10px] sm:text-xs font-bold uppercase text-ink/40 font-dm">Pending Feedback</div>
              </div>
            </div>
          </div>
          <div className="flex gap-3">
            <button className="memphis-btn btn-primary text-xs" onClick={() => navigate('/trainees')}>
              Manage Trainees <ArrowRight size={14} />
            </button>
            <button className="memphis-btn btn-secondary text-xs" onClick={() => navigate('/trainer/feedback-requests')}>
              View Feedback Requests <ArrowRight size={14} />
            </button>
          </div>
        </div>
      )}

      {/* Employer view */}
      {userRole === 'EMPLOYER' && (
        <div className="space-y-6">
          <div className="memphis-card-static p-4 sm:p-6">
            <h3 className="font-bricolage font-extrabold text-lg sm:text-xl text-ink mb-3 sm:mb-4">
              Feedback Overview
            </h3>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 sm:gap-4">
              <div className="p-3 sm:p-4 bg-white border-2 border-ink rounded-xl text-center" style={{ boxShadow: '3px 3px 0 #17140D' }}>
                <div className="font-bricolage font-extrabold text-2xl sm:text-3xl text-coral mb-1">{data.pending_feedback || 0}</div>
                <div className="text-[10px] sm:text-xs font-bold uppercase text-ink/40 font-dm">Pending Feedback</div>
              </div>
              <div className="p-3 sm:p-4 bg-white border-2 border-ink rounded-xl text-center" style={{ boxShadow: '3px 3px 0 #17140D' }}>
                <div className="font-bricolage font-extrabold text-2xl sm:text-3xl text-teal mb-1">{data.completed_feedback || 0}</div>
                <div className="text-[10px] sm:text-xs font-bold uppercase text-ink/40 font-dm">Completed</div>
              </div>
              <div className="p-3 sm:p-4 bg-white border-2 border-ink rounded-xl text-center" style={{ boxShadow: '3px 3px 0 #17140D' }}>
                <div className="font-bricolage font-extrabold text-2xl sm:text-3xl text-violet mb-1">{data.total_employees || 0}</div>
                <div className="text-[10px] sm:text-xs font-bold uppercase text-ink/40 font-dm">Employees</div>
              </div>
            </div>
          </div>
          <div className="flex gap-3">
            <button className="memphis-btn btn-primary text-xs" onClick={() => navigate('/employer/feedback-requests')}>
              View Feedback Requests <ArrowRight size={14} />
            </button>
            <button className="memphis-btn btn-secondary text-xs" onClick={() => navigate('/employment')}>
              View Employees <ArrowRight size={14} />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
