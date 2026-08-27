import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { alertsAPI } from '../services/api';
import { Lightbulb, ArrowRight, AlertTriangle, CheckCircle, TrendingUp, Loader2 } from 'lucide-react';

const priorityColors = {
  HIGH: { bg: '#FF5B57', text: 'white', label: 'High Priority' },
  MEDIUM: { bg: '#FFC531', text: '#17140D', label: 'Medium' },
  LOW: { bg: '#12B3A4', text: 'white', label: 'Low' },
};

export default function AIInsights() {
  const navigate = useNavigate();
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const response = await alertsAPI.getRecommendations();
        setRecommendations(response.data.items || []);
      } catch (err) {
        console.error('Failed to load recommendations');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  if (loading) {
    return (
      <div className=" text-center py-20">
        <Loader2 size={40} className="text-ink/30 mx-auto mb-4 animate-spin" />
        <p className="text-sm text-ink/50 font-dm">Loading recommendations...</p>
      </div>
    );
  }

  const highCount = recommendations.filter(r => r.priority === 'HIGH').length;
  const mediumCount = recommendations.filter(r => r.priority === 'MEDIUM').length;

  return (
    <div className="">
      <div className="mb-6 sm:mb-10">
        <h1 className="font-bricolage font-extrabold text-[40px] leading-[1.1] text-ink mb-3">
          Data-Driven Recommendations
        </h1>
        <p className="text-base text-ink/50 font-dm max-w-xl">
          Actionable insights and intervention suggestions for programme improvement.
        </p>
      </div>

      {/* Summary strip */}
      <div className="memphis-card-static p-3 sm:p-4 mb-6 sm:mb-10 flex flex-wrap items-center gap-3 sm:gap-6">
        <div className="flex items-center gap-2">
          <Lightbulb size={18} className="text-mustard" />
          <span className="font-bricolage font-bold text-sm text-ink">{recommendations.length} recommendations</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded-full bg-coral border-2 border-ink" />
          <span className="text-xs font-bold font-dm text-ink/60">{highCount} high priority</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded-full bg-mustard border-2 border-ink" />
          <span className="text-xs font-bold font-dm text-ink/60">{mediumCount} medium</span>
        </div>
      </div>

      {/* Recommendations */}
      <div className="space-y-4 sm:space-y-6">
        {recommendations.map((rec, i) => {
          const pColor = priorityColors[rec.priority] || priorityColors.MEDIUM;
          return (
            <div
              key={rec.id || i}
              className="memphis-card-static overflow-hidden animate-fade-in-up"
              style={{ animationDelay: `${i * 0.1}s` }}
            >
              <div className="px-6 py-2 flex items-center justify-between" style={{ backgroundColor: pColor.bg, color: pColor.text }}>
                <span className="font-bold font-dm text-xs uppercase tracking-wider">{pColor.label}</span>
                {rec.programme_name && <span className="font-dm text-xs opacity-80">{rec.programme_name}</span>}
              </div>
              <div className="p-6">
                <h3 className="font-bricolage font-extrabold text-xl text-ink mb-4 leading-tight">{rec.title}</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-5">
                  {rec.problem && (
                    <div className="p-4 bg-cream rounded-xl border-2 border-ink/10">
                      <div className="flex items-center gap-2 mb-2">
                        <AlertTriangle size={14} className="text-mustard" />
                        <span className="text-[10px] font-bold uppercase tracking-wider text-ink/50 font-dm">Problem</span>
                      </div>
                      <p className="text-sm text-ink font-dm leading-relaxed">{rec.problem}</p>
                    </div>
                  )}
                  {rec.recommendation && (
                    <div className="p-4 bg-teal/5 rounded-xl border-2 border-teal/20">
                      <div className="flex items-center gap-2 mb-2">
                        <CheckCircle size={14} className="text-teal" />
                        <span className="text-[10px] font-bold uppercase tracking-wider text-ink/50 font-dm">Recommendation</span>
                      </div>
                      <p className="text-sm text-ink font-dm leading-relaxed">{rec.recommendation}</p>
                    </div>
                  )}
                </div>
                {rec.impact && (
                  <div className="flex items-center gap-2 mb-4 p-3 bg-violet/5 rounded-xl border-2 border-violet/20">
                    <TrendingUp size={14} className="text-violet" />
                    <span className="text-sm font-dm text-ink">Expected impact: {rec.impact}</span>
                  </div>
                )}
                <div className="flex gap-2">
                  <button className="memphis-btn btn-ai text-xs" onClick={() => navigate('/skill-gaps')}>
                    View skill gaps <ArrowRight size={14} />
                  </button>
                  <button className="memphis-btn btn-secondary text-xs" onClick={() => navigate('/programmes')}>
                    View programmes <ArrowRight size={14} />
                  </button>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
