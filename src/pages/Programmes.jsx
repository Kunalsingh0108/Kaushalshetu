import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import ProgrammeCard from '../components/ProgrammeCard';
import { programmesAPI } from '../services/api';
import { Loader2 } from 'lucide-react';

// Transform API programme data to match ProgrammeCard expectations
function transformProgramme(p) {
  const a = p.analytics || {};
  const healthScore = Math.round(
    (a.placement_rate || 0) * 0.3 +
    (a.skill_alignment || 0) * 0.3 +
    (a.retention_180_day || 0) * 0.2 +
    (a.job_relevance || 0) * 0.2
  );
  return {
    id: p.id,
    name: p.name,
    health: healthScore,
    status: healthScore >= 75 ? 'Healthy' : healthScore >= 55 ? 'Needs Attention' : 'Critical',
    trainees: a.total_trainees || 0,
    placement: a.placement_rate || 0,
    skillMatch: a.skill_alignment || 0,
    retention: a.retention_180_day || 0,
    jobRelevance: a.job_relevance || 0,
    avgTimeToJob: Math.round(a.median_time_to_job || 0),
    skills: a.programme_skills || [],
    color: '#12B3A4',
  };
}

export default function Programmes() {
  const navigate = useNavigate();
  const [programmes, setProgrammes] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const response = await programmesAPI.list({ limit: 50 });
        const items = (response.data.items || []).map(transformProgramme);
        setProgrammes(items);
      } catch (err) {
        console.error('Failed to load programmes');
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
        <p className="text-sm text-ink/50 font-dm">Loading programmes...</p>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-6 sm:mb-10">
        <h1 className="font-bricolage font-extrabold text-[40px] leading-[1.1] text-ink mb-3">
          Programme Intelligence
        </h1>
        <p className="text-base text-ink/50 font-dm max-w-xl">
          Health, performance, and outcomes across all training programmes.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 sm:gap-5">
        {programmes.map((p, i) => (
          <div key={p.id} className="animate-fade-in-up" style={{ animationDelay: `${i * 0.05}s` }}>
            <ProgrammeCard programme={p} />
          </div>
        ))}
      </div>
    </div>
  );
}
