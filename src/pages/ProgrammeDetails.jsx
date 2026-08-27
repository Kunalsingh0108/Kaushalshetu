import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar
} from 'recharts';
import HealthBadge from '../components/HealthBadge';
import SkillBar from '../components/SkillBar';
import ChartCard from '../components/ChartCard';
import { programmesAPI, skillsAPI } from '../services/api';
import { Users, Briefcase, Clock, Target, Award, ArrowLeft, TrendingUp, Loader2, AlertTriangle } from 'lucide-react';

export default function ProgrammeDetails() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [programme, setProgramme] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [skillMatch, setSkillMatch] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const response = await programmesAPI.get(id);
        setProgramme(response.data);

        // Try to get skill match data
        try {
          const matchRes = await skillsAPI.match({ programme_id: id });
          setSkillMatch(matchRes.data);
        } catch {}
      } catch (err) {
        setError('Programme not found');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [id]);

  if (loading) {
    return (
      <div className="max-w-[1400px] mx-auto text-center py-20">
        <Loader2 size={40} className="text-ink/30 mx-auto mb-4 animate-spin" />
        <p className="text-sm text-ink/50 font-dm">Loading programme details...</p>
      </div>
    );
  }

  if (error || !programme) {
    return (
      <div className="max-w-[1400px] mx-auto text-center py-20">
        <div className="w-20 h-20 mx-auto mb-4 bg-coral/10 rounded-2xl border-3 border-ink flex items-center justify-center">
          <span className="text-4xl">?</span>
        </div>
        <h2 className="font-bricolage font-extrabold text-2xl text-ink mb-2">Programme not found</h2>
        <p className="text-ink/50 font-dm mb-4">{error}</p>
        <button className="memphis-btn btn-primary" onClick={() => navigate('/programmes')}>Back to Programmes</button>
      </div>
    );
  }

  const a = programme.analytics || {};
  const healthScore = Math.round((a.placement_rate || 0) * 0.3 + (a.skill_alignment || 0) * 0.3 + (a.retention_180_day || 0) * 0.2 + (a.job_relevance || 0) * 0.2);

  const kpis = [
    { label: 'Placement', value: `${a.placement_rate || 0}%`, icon: Briefcase, color: '#12B3A4' },
    { label: 'Skill Alignment', value: `${a.skill_alignment || 0}%`, icon: Target, color: '#6B5BE6' },
    { label: '180-Day Retention', value: `${a.retention_180_day || 0}%`, icon: TrendingUp, color: '#3AA0FF' },
    { label: 'Job Relevance', value: `${a.job_relevance || 0}%`, icon: Award, color: '#FFC531' },
    { label: 'Median Time to Job', value: `${Math.round(a.median_time_to_job || 0)} days`, icon: Clock, color: '#FF5B57' },
    { label: 'Total Trainees', value: (a.total_trainees || 0).toLocaleString(), icon: Users, color: '#12B3A4' },
  ];

  const retentionData = [
    { name: '30-Day', value: a.retention_30_day || 0 },
    { name: '90-Day', value: a.retention_90_day || 0 },
    { name: '180-Day', value: a.retention_180_day || 0 },
    { name: '365-Day', value: a.retention_365_day || 0 },
  ];

  return (
    <div className="max-w-[1400px] mx-auto">
      <button onClick={() => navigate('/programmes')} className="memphis-btn btn-secondary mb-6 text-xs">
        <ArrowLeft size={14} /> Back to Programmes
      </button>

      {/* Header */}
      <div className="memphis-card-static p-6 relative mb-10">
        <div className="flex flex-col md:flex-row md:items-center gap-4">
          <div className="flex-1">
            <div className="flex items-center gap-3 mb-1 flex-wrap">
              <h1 className="font-bricolage font-extrabold text-3xl text-ink">{programme.name}</h1>
              <HealthBadge score={healthScore} size="large" />
            </div>
            <p className="text-sm text-ink/50 font-dm">
              {a.total_trainees || 0} trainees • {programme.sector || 'N/A'} • {programme.duration_weeks || 0} weeks
            </p>
          </div>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-3 xl:grid-cols-6 gap-3 sm:gap-5 mb-8 sm:mb-12">
        {kpis.map((kpi, i) => {
          const Icon = kpi.icon;
          return (
            <div key={kpi.label} className="memphis-card p-4 animate-fade-in-up" style={{ animationDelay: `${i * 0.05}s` }}>
              <div className="flex items-center gap-2 mb-2">
                <div className="w-8 h-8 rounded-lg border-2 border-ink flex items-center justify-center" style={{ backgroundColor: `${kpi.color}20` }}>
                  <Icon size={16} style={{ color: kpi.color }} strokeWidth={2.5} />
                </div>
              </div>
              <div className="text-[10px] font-bold uppercase text-ink/40 font-dm">{kpi.label}</div>
              <div className="font-bricolage font-extrabold text-2xl text-ink">{kpi.value}</div>
            </div>
          );
        })}
      </div>

      {/* Retention Curve + Skill Match */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 sm:gap-8 mb-8 sm:mb-12">
        <ChartCard title="Retention Curve" subtitle="Employment retention at key milestones">
          <div style={{ height: 280 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={retentionData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e8e2d5" />
                <XAxis dataKey="name" tick={{ fontSize: 11, fontFamily: 'DM Sans', fill: '#17140D', fontWeight: 600 }} axisLine={{ stroke: '#17140D', strokeWidth: 2 }} tickLine={false} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11, fontFamily: 'DM Sans', fill: '#17140D', fontWeight: 600 }} axisLine={{ stroke: '#17140D', strokeWidth: 2 }} tickLine={false} />
                <Tooltip contentStyle={{ backgroundColor: '#F5EFE2', border: '3px solid #17140D', borderRadius: 12, boxShadow: '5px 5px 0 #17140D', fontFamily: 'DM Sans' }} />
                <Bar dataKey="value" fill="#3AA0FF" stroke="#17140D" strokeWidth={2} radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>

        <ChartCard title="Programme Skills" subtitle="Training coverage scores">
          <div className="space-y-1">
            {(a.programme_skills || []).length > 0 ? (
              a.programme_skills.map((s, i) => (
                <SkillBar key={typeof s === 'string' ? s : i} name={typeof s === 'string' ? s : s.name} value={typeof s === 'object' ? s.coverage : 70} color={typeof s === 'object' && s.coverage >= 80 ? '#12B3A4' : '#FFC531'} />
              ))
            ) : (
              <p className="text-sm text-ink/40 font-dm">No skill data available</p>
            )}
          </div>
        </ChartCard>
      </div>

      {/* Skill Match */}
      {skillMatch && (
        <div className="memphis-card-static p-6 mb-12">
          <h3 className="font-bricolage font-extrabold text-xl text-ink mb-4">
            Skill Match Analysis
            <span className="ml-3 font-bricolage text-teal">{skillMatch.alignment_score}% alignment</span>
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <h4 className="text-xs font-bold uppercase text-ink/40 font-dm mb-2">Matched Skills</h4>
              <div className="flex flex-wrap gap-2">
                {(skillMatch.matched_skills || []).map(s => (
                  <span key={s} className="memphis-chip text-xs bg-teal/10 text-teal border-teal">{s}</span>
                ))}
              </div>
            </div>
            <div>
              <h4 className="text-xs font-bold uppercase text-ink/40 font-dm mb-2">Missing Skills</h4>
              <div className="flex flex-wrap gap-2">
                {(skillMatch.missing_skills || []).map(s => (
                  <span key={s} className="memphis-chip text-xs bg-coral/10 text-coral border-coral">{s}</span>
                ))}
              </div>
            </div>
            <div>
              <h4 className="text-xs font-bold uppercase text-ink/40 font-dm mb-2">Extra Skills (Training Only)</h4>
              <div className="flex flex-wrap gap-2">
                {(skillMatch.extra_skills || []).map(s => (
                  <span key={s} className="memphis-chip text-xs bg-violet/10 text-violet border-violet">{s}</span>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Employer Feedback Insights */}
      {a.employer_feedback_insights && (
        <div className="memphis-card-static p-6 mb-8 sm:mb-12">
          <h3 className="font-bricolage font-extrabold text-xl text-ink mb-4">
            Employer Feedback Insights
          </h3>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 sm:gap-4 mb-4">
            {[
              { label: 'Technical Skills', value: a.employer_feedback_insights.avg_technical_rating || 0, max: 5 },
              { label: 'Communication', value: a.employer_feedback_insights.avg_communication_rating || 0, max: 5 },
              { label: 'Work Readiness', value: a.employer_feedback_insights.avg_work_readiness_rating || 0, max: 5 },
              { label: 'Training Relevance', value: a.employer_feedback_insights.avg_training_relevance_rating || 0, max: 5 },
            ].map(m => (
              <div key={m.label} className="text-center p-3 bg-white border-2 border-ink rounded-xl">
                <div className="font-bricolage font-extrabold text-2xl text-ink">{typeof m.value === 'number' ? m.value.toFixed(1) : 'N/A'}</div>
                <div className="text-[10px] font-bold uppercase text-ink/40 font-dm">{m.label}</div>
                <div className="w-full h-2 border border-ink/30 overflow-hidden mt-2 bg-cream">
                  <div className="h-full bg-teal" style={{ width: (m.value / m.max * 100) + "%" }} />
                </div>
              </div>
            ))}
          </div>
          {a.employer_feedback_insights.total_feedbacks > 0 && (
            <p className="text-xs text-ink/50 font-dm">
              Based on {a.employer_feedback_insights.total_feedbacks} employer feedback responses
            </p>
          )}
          {a.employer_feedback_insights.top_missing_skills && a.employer_feedback_insights.top_missing_skills.length > 0 && (
            <div className="mt-4">
              <h4 className="text-xs font-bold uppercase text-ink/40 font-dm mb-2">Top Missing Skills (from Employer Feedback)</h4>
              <div className="flex flex-wrap gap-2">
                {a.employer_feedback_insights.top_missing_skills.map((s, i) => (
                  <span key={i} className="memphis-chip text-xs bg-coral/10 text-coral border-coral">{s}</span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Skill Gaps */}
      {a.skill_gaps && a.skill_gaps.length > 0 && (
        <div className="memphis-card-static p-6">
          <h3 className="font-bricolage font-extrabold text-xl text-ink mb-4">Skill Gaps</h3>
          <div className="space-y-3">
            {a.skill_gaps.map((gap, i) => (
              <div key={i} className="flex items-center gap-3 p-3 bg-white border-2 border-ink rounded-xl">
                <span className="font-bold font-dm text-sm text-ink w-40">{gap.skill}</span>
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="text-[10px] font-bold uppercase text-ink/40 font-dm w-16">Training</span>
                    <div className="flex-1 h-3 border-2 border-ink overflow-hidden bg-cream">
                      <div className="h-full bg-teal" style={{ width: `${gap.training_coverage || 0}%` }} />
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] font-bold uppercase text-ink/40 font-dm w-16">Demand</span>
                    <div className="flex-1 h-3 border-2 border-ink overflow-hidden bg-cream">
                      <div className="h-full bg-violet" style={{ width: `${gap.market_demand || 0}%` }} />
                    </div>
                  </div>
                </div>
                <span className={`memphis-chip text-[10px] ${gap.gap_level === 'HIGH' ? 'chip-critical' : gap.gap_level === 'MEDIUM' ? 'chip-attention' : 'chip-healthy'}`}>
                  {gap.gap_level}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
