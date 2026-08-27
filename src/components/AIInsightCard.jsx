import React from 'react';
import { useNavigate } from 'react-router-dom';
import { AIDecorations } from './MemphisShapes';
import { Sparkles, ArrowRight } from 'lucide-react';

export default function AIInsightCard({ insight }) {
  const navigate = useNavigate();

  return (
    <div className="relative memphis-card-static overflow-hidden" style={{ backgroundColor: '#6B5BE6' }}>
      <AIDecorations />
      <div className="relative p-6" style={{ zIndex: 1 }}>
        <div className="flex items-center gap-2 mb-4">
          <div className="w-8 h-8 bg-white/20 rounded-lg flex items-center justify-center border-2 border-white/30">
            <Sparkles size={18} className="text-white" />
          </div>
          <span className="text-white/80 text-xs font-bold uppercase tracking-wider font-dm">
            AI spotted something
          </span>
        </div>

        <h3 className="font-bricolage font-extrabold text-xl text-white mb-4 leading-tight">
          {insight.headline}
        </h3>

        <div className="space-y-3 mb-5">
          <div>
            <div className="text-[10px] font-bold uppercase tracking-wider text-white/50 font-dm mb-1">
              Why it matters
            </div>
            <p className="text-sm text-white/85 font-dm leading-relaxed">
              {insight.why}
            </p>
          </div>

          <div>
            <div className="text-[10px] font-bold uppercase tracking-wider text-white/50 font-dm mb-1">
              Recommendation
            </div>
            <p className="text-sm text-white/85 font-dm leading-relaxed">
              {insight.recommendation}
            </p>
          </div>
        </div>

        <div className="flex gap-2">
          <button
            className="memphis-btn bg-white text-ink border-white/30"
            style={{ boxShadow: '3px 3px 0 rgba(255,255,255,0.3)' }}
            onClick={() => navigate('/skill-gaps')}
          >
            View skill gaps <ArrowRight size={14} />
          </button>
          <button
            className="memphis-btn bg-white/20 text-white border-white/30"
            style={{ boxShadow: '3px 3px 0 rgba(255,255,255,0.2)' }}
            onClick={() => navigate('/programmes/electrical-technician')}
          >
            View programme <ArrowRight size={14} />
          </button>
        </div>

        {insight.affected && (
          <div className="mt-4 pt-3 border-t border-white/20">
            <span className="text-xs text-white/50 font-dm">
              Affects: {insight.affected}
            </span>
          </div>
        )}
      </div>
    </div>
  );
}
