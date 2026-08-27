import React from 'react';
import { Users, Briefcase, Clock, ShieldCheck, Target, Zap, TrendingUp, TrendingDown } from 'lucide-react';

const iconMap = {
  users: Users,
  briefcase: Briefcase,
  clock: Clock,
  'shield-check': ShieldCheck,
  target: Target,
  zap: Zap,
};

export default function KPICard({ label, value, trend, trendUp, icon, color, delay = 0 }) {
  const Icon = iconMap[icon] || Zap;

  return (
    <div
      className="memphis-card p-3 sm:p-5 relative overflow-hidden animate-fade-in-up"
      style={{ animationDelay: `${delay}s` }}
    >
      <div className="flex items-start justify-between mb-2 sm:mb-3">
        <div
          className="w-8 h-8 sm:w-10 sm:h-10 flex items-center justify-center rounded-lg border-2 border-ink"
          style={{ backgroundColor: `${color}20` }}
        >
          <Icon size={16} className="sm:hidden" style={{ color }} strokeWidth={2.5} />
          <Icon size={20} className="hidden sm:block" style={{ color }} strokeWidth={2.5} />
        </div>
        {trend && (
          <div className={`flex items-center gap-1 text-[10px] sm:text-xs font-bold font-dm ${trendUp ? 'text-teal' : 'text-coral'}`}>
            {trendUp ? <TrendingUp size={12} /> : <TrendingDown size={12} />}
            {trend}
          </div>
        )}
      </div>
      <div className="text-[9px] sm:text-xs font-bold uppercase tracking-wider text-ink/50 font-dm mb-0.5 sm:mb-1">
        {label}
      </div>
      <div className="font-bricolage text-xl sm:text-[28px] font-extrabold text-ink leading-none">
        {value}
      </div>
    </div>
  );
}
