import React from 'react';
import { journeyFunnel } from '../data/mockData';

export default function EmploymentJourney() {
  const maxCount = journeyFunnel[0].count;

  return (
    <div className="memphis-card-static p-6">
      <h3 className="font-bricolage font-extrabold text-xl text-ink mb-1">
        From training to first job
      </h3>
      <p className="text-sm text-ink/50 font-dm mb-6">
        Tracking the complete trainee employment journey
      </p>

      <div className="space-y-3">
        {journeyFunnel.map((step, i) => {
          const percentage = (step.count / maxCount) * 100;
          const dropoff = i > 0
            ? ((journeyFunnel[i - 1].count - step.count) / journeyFunnel[i - 1].count * 100).toFixed(1)
            : null;

          return (
            <div key={step.stage} className="animate-fade-in-up" style={{ animationDelay: `${i * 0.08}s` }}>
              <div className="flex items-center justify-between mb-1.5">
                <div className="flex items-center gap-2">
                  <div
                    className="w-3 h-3 rounded-sm border-2 border-ink"
                    style={{ backgroundColor: step.color }}
                  />
                  <span className="text-sm font-bold font-dm text-ink uppercase tracking-wide">
                    {step.stage}
                  </span>
                </div>
                <div className="flex items-center gap-3">
                  {dropoff && (
                    <span className="text-[11px] font-bold font-dm text-coral">
                      -{dropoff}%
                    </span>
                  )}
                  <span className="font-bricolage font-extrabold text-lg text-ink">
                    {step.count.toLocaleString()}
                  </span>
                </div>
              </div>
              <div className="w-full h-7 border-2 border-ink overflow-hidden bg-white">
                <div
                  className="h-full transition-all duration-1000 ease-out flex items-center justify-end pr-2"
                  style={{
                    width: `${percentage}%`,
                    backgroundColor: step.color,
                  }}
                >
                </div>
              </div>
              {i < journeyFunnel.length - 1 && (
                <div className="flex justify-center py-0.5">
                  <svg width="12" height="10" viewBox="0 0 12 10" fill="none">
                    <path d="M6 0 L6 6 M3 4 L6 7 L9 4" stroke="#17140D" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
                  </svg>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
