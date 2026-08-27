import React from 'react';
import { useNavigate } from 'react-router-dom';
import HealthBadge from './HealthBadge';
import { ChevronRight } from 'lucide-react';

export default function ProgrammeCard({ programme }) {
  const navigate = useNavigate();

  return (
    <div
      className="memphis-card-sm p-5 cursor-pointer group"
      onClick={() => navigate(`/programmes/${programme.id}`)}
    >
      <div className="flex items-start justify-between mb-3">
        <h4 className="font-bricolage font-extrabold text-lg text-ink leading-tight">
          {programme.name}
        </h4>
        <HealthBadge score={programme.health} />
      </div>

      <div className="flex items-baseline gap-2 mb-4">
        <span className="font-bricolage font-extrabold text-4xl text-ink">
          {programme.health}
        </span>
        <span className="text-xs font-bold uppercase tracking-wider text-ink/40 font-dm">
          Health Score
        </span>
      </div>

      <div className="grid grid-cols-3 gap-3 mb-3">
        <div>
          <div className="text-[10px] font-bold uppercase text-ink/40 font-dm">Placement</div>
          <div className="font-bricolage font-bold text-sm text-ink">{programme.placement}%</div>
        </div>
        <div>
          <div className="text-[10px] font-bold uppercase text-ink/40 font-dm">Retention</div>
          <div className="font-bricolage font-bold text-sm text-ink">{programme.retention}%</div>
        </div>
        <div>
          <div className="text-[10px] font-bold uppercase text-ink/40 font-dm">Skill Match</div>
          <div className="font-bricolage font-bold text-sm text-ink">{programme.skillMatch}%</div>
        </div>
      </div>

      <div className="flex items-center justify-between pt-3 border-t-2 border-ink/10">
        <span className="text-xs font-dm text-ink/40">
          {programme.trainees.toLocaleString()} trainees
        </span>
        <span className="flex items-center gap-1 text-xs font-bold text-ink/60 font-dm group-hover:text-ink transition-colors">
          View details <ChevronRight size={14} className="group-hover:translate-x-1 transition-transform" />
        </span>
      </div>
    </div>
  );
}
