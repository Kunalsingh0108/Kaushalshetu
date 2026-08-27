import React, { useState, useEffect } from 'react';
import {
  RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis,
  Radar, ResponsiveContainer, Legend
} from 'recharts';
import ChartCard from '../components/ChartCard';
import { skillsAPI, programmesAPI } from '../services/api';
import { AlertTriangle, CheckCircle, XCircle, Target, TrendingDown, Loader2 } from 'lucide-react';

const severityColors = {
  HIGH: '#FF5B57',
  MEDIUM: '#FFC531',
  LOW: '#12B3A4',
};

const severityBg = {
  HIGH: '#ffe0df',
  MEDIUM: '#fff3d1',
  LOW: '#d4f5f2',
};

export default function SkillGaps() {
  const [gaps, setGaps] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [sortBy, setSortBy] = useState('gap');
  const [programmeFilter, setProgrammeFilter] = useState('');
  const [programmes, setProgrammes] = useState([]);

  useEffect(() => {
    programmesAPI.list({ limit: 50 }).then(res => {
      setProgrammes(res.data.items || []);
    }).catch(() => {});
  }, []);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const params = {};
        if (programmeFilter) params.programme_id = programmeFilter;
        const response = await skillsAPI.getGaps(params);
        setGaps(response.data);
      } catch (err) {
        setError('Failed to load skill gap data');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [programmeFilter]);

  if (loading) {
    return (
      <div className="text-center py-20">
        <Loader2 size={40} className="text-ink/30 mx-auto mb-4 animate-spin" />
        <p className="text-sm text-ink/50 font-dm">Loading skill gap analysis...</p>
      </div>
    );
  }

  if (error || !gaps) {
    return (
      <div className="text-center py-20">
        <XCircle size={40} className="text-coral mx-auto mb-4" />
        <p className="text-sm text-ink/50 font-dm">{error || 'No data available'}</p>
      </div>
    );
  }

  const sortedGaps = [...(gaps.items || [])].sort((a, b) => {
    if (sortBy === 'gap') return (b.gap_score || 0) - (a.gap_score || 0);
    return (a.skill_name || '').localeCompare(b.skill_name || '');
  });

  const summaryMetrics = [
    { label: 'Critical Gaps', value: gaps.summary?.critical_gaps || 0, icon: XCircle, color: '#FF5B57' },
    { label: 'Moderate Gaps', value: gaps.summary?.moderate_gaps || 0, icon: AlertTriangle, color: '#FFC531' },
    { label: 'Low Gaps', value: gaps.summary?.low_gaps || 0, icon: Target, color: '#3AA0FF' },
    { label: 'Matched Skills', value: gaps.summary?.matched || 0, icon: CheckCircle, color: '#12B3A4' },
  ];

  // Radar data from top 10 gaps
  const radarData = sortedGaps.slice(0, 10).map(g => ({
    skill: g.skill_name?.substring(0, 12) || '',
    taught: g.training_coverage || 0,
    required: g.market_demand || 0,
  }));

  return (
    <div>
      <div className="mb-6 sm:mb-10">
        <h1 className="font-bricolage font-extrabold text-2xl sm:text-3xl lg:text-[40px] leading-[1.1] text-ink mb-2 sm:mb-3 max-w-2xl">
          Where training misses the market.
        </h1>
        <p className="text-base text-ink/50 font-dm max-w-xl leading-relaxed">
          Skills taught by programmes versus skills demanded by industry.
        </p>
      </div>

      {/* Programme Filter */}
      <div className="mb-6">
        <div className="memphis-card-static p-4 flex flex-wrap items-center gap-4">
          <label className="text-xs font-bold uppercase tracking-wider text-ink/50 font-dm">Filter by Programme</label>
          <select
            value={programmeFilter}
            onChange={e => setProgrammeFilter(e.target.value)}
            className="h-9 px-3 text-sm font-dm bg-white border-2 border-ink rounded-lg outline-none cursor-pointer"
          >
            <option value="">All Programmes</option>
            {programmes.map(p => (
              <option key={p.id} value={p.id}>{p.name}</option>
            ))}
          </select>
          {programmeFilter && (
            <button
              onClick={() => setProgrammeFilter('')}
              className="memphis-chip text-[10px] cursor-pointer bg-coral/10 text-coral border-coral"
            >
              Clear filter
            </button>
          )}
        </div>
      </div>

      {/* Summary Metrics */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 sm:gap-5 mb-6 sm:mb-10">
        {summaryMetrics.map((m, i) => {
          const Icon = m.icon;
          return (
            <div key={m.label} className="memphis-card p-5 animate-fade-in-up" style={{ animationDelay: `${i * 0.05}s` }}>
              <div className="flex items-center gap-3 mb-2">
                <div className="w-10 h-10 rounded-lg border-2 border-ink flex items-center justify-center" style={{ backgroundColor: `${m.color}20` }}>
                  <Icon size={20} style={{ color: m.color }} strokeWidth={2.5} />
                </div>
              </div>
              <div className="text-[10px] font-bold uppercase tracking-wider text-ink/40 font-dm mb-1">{m.label}</div>
              <div className="font-bricolage font-extrabold text-3xl text-ink">{m.value}</div>
            </div>
          );
        })}
      </div>

      {/* Main content */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 sm:gap-8 mb-6 sm:mb-10">
        {/* Skill Gap Matrix */}
        <ChartCard
          title="Skill Gap Matrix"
          subtitle="Training coverage vs. market demand"
          actions={
            <div className="flex gap-1">
              {['gap', 'skill'].map(s => (
                <button
                  key={s}
                  onClick={() => setSortBy(s)}
                  className={`memphis-chip text-[10px] cursor-pointer ${sortBy === s ? 'bg-ink text-white border-ink' : 'bg-white text-ink'}`}
                  style={{ boxShadow: sortBy === s ? 'none' : '2px 2px 0 #17140D' }}
                >
                  {s.charAt(0).toUpperCase() + s.slice(1)}
                </button>
              ))}
            </div>
          }
        >
          <div className="space-y-4 max-h-[520px] overflow-y-auto pr-2">
            {sortedGaps.map((gap, i) => (
              <div key={gap.id || i} className="p-4 bg-white border-2 border-ink rounded-xl animate-fade-in-up" style={{ animationDelay: `${i * 0.03}s` }}>
                <div className="flex items-center justify-between mb-3">
                  <span className="font-bricolage font-bold text-sm text-ink">{gap.skill_name}</span>
                  <span
                    className="memphis-chip text-[10px]"
                    style={{
                      backgroundColor: severityBg[gap.gap_level] || '#d4f5f2',
                      color: severityColors[gap.gap_level] || '#12B3A4',
                      borderColor: severityColors[gap.gap_level] || '#12B3A4',
                    }}
                  >
                    {gap.gap_level || 'N/A'}
                  </span>
                </div>
                <div className="flex items-center gap-3 mb-2">
                  <span className="text-[10px] font-bold uppercase text-ink/40 font-dm w-16 flex-shrink-0">Training</span>
                  <div className="flex-1 h-5 border-2 border-ink overflow-hidden bg-cream">
                    <div className="h-full" style={{ width: `${gap.training_coverage || 0}%`, backgroundColor: '#12B3A4' }} />
                  </div>
                  <span className="font-bricolage font-bold text-xs text-ink w-10 text-right">{Math.round(gap.training_coverage || 0)}%</span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-[10px] font-bold uppercase text-ink/40 font-dm w-16 flex-shrink-0">Market</span>
                  <div className="flex-1 h-5 border-2 border-ink overflow-hidden bg-cream">
                    <div className="h-full" style={{ width: `${gap.market_demand || 0}%`, backgroundColor: '#6B5BE6' }} />
                  </div>
                  <span className="font-bricolage font-bold text-xs text-ink w-10 text-right">{Math.round(gap.market_demand || 0)}%</span>
                </div>
                {gap.gap_score > 0 && (
                  <div className="mt-2 flex items-center gap-1">
                    <TrendingDown size={12} className="text-coral" />
                    <span className="text-[10px] font-bold font-dm text-coral">{Math.round(gap.gap_score)}% gap</span>
                  </div>
                )}
              </div>
            ))}
          </div>
        </ChartCard>

        {/* Radar Chart */}
        <ChartCard
          title="Skills Taught vs. Skills Required"
          subtitle="Training coverage mapped against market demand"
        >
          <div style={{ height: 480 }}>
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart data={radarData} outerRadius={180}>
                <PolarGrid stroke="#e8e2d5" />
                <PolarAngleAxis dataKey="skill" tick={{ fontSize: 11, fontFamily: 'DM Sans', fontWeight: 700, fill: '#17140D' }} />
                <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fontSize: 10, fontFamily: 'DM Sans', fill: '#17140D' }} axisLine={{ stroke: '#17140D', strokeWidth: 2 }} />
                <Radar name="Skills Taught" dataKey="taught" stroke="#12B3A4" fill="#12B3A4" fillOpacity={0.2} strokeWidth={3} />
                <Radar name="Market Demand" dataKey="required" stroke="#6B5BE6" fill="#6B5BE6" fillOpacity={0.15} strokeWidth={3} strokeDasharray="5 3" />
                <Legend wrapperStyle={{ fontFamily: 'DM Sans', fontWeight: 700, fontSize: 12 }} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>
      </div>
    </div>
  );
}
