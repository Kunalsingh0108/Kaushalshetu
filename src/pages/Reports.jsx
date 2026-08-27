import React from 'react';
import { DashboardDecorations } from '../components/MemphisShapes';
import { reports } from '../data/mockData';
import {
  BarChart3, Briefcase, Target, Map, Sparkles,
  Download, FileText, ArrowRight
} from 'lucide-react';

const iconMap = {
  'bar-chart': BarChart3,
  briefcase: Briefcase,
  target: Target,
  map: Map,
  sparkles: Sparkles,
};

const colorMap = {
  'Programme Performance': '#12B3A4',
  'Employment Outcomes': '#FF5B57',
  'Skill Gap Analysis': '#6B5BE6',
  'Regional Performance': '#3AA0FF',
  'AI Intervention': '#FFC531',
};

export default function Reports() {
  return (
    <div className="max-w-[1400px] mx-auto">
      <div className="relative mb-10">
        <DashboardDecorations />
        <div className="relative" style={{ zIndex: 1 }}>
          <h1 className="font-bricolage font-extrabold text-[40px] leading-[1.1] text-ink mb-3">
            Generate{' '}
            Reports
          </h1>
          <p className="text-base text-ink/50 font-dm max-w-xl">
            Export programme, employment, and skill gap intelligence.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {reports.map((report, i) => {
          const Icon = iconMap[report.icon] || FileText;
          const color = colorMap[report.type] || '#12B3A4';
          return (
            <div
              key={report.id}
              className="memphis-card p-6 animate-fade-in-up"
              style={{ animationDelay: `${i * 0.08}s` }}
            >
              <div
                className="w-12 h-12 rounded-xl border-2 border-ink flex items-center justify-center mb-4"
                style={{ backgroundColor: `${color}20` }}
              >
                <Icon size={22} style={{ color }} strokeWidth={2.5} />
              </div>

              <h3 className="font-bricolage font-extrabold text-lg text-ink mb-2">
                {report.name}
              </h3>
              <p className="text-sm text-ink/50 font-dm mb-5 leading-relaxed">
                {report.description}
              </p>

              <div className="flex gap-2">
                <button className="memphis-btn btn-primary text-xs">
                  <Download size={14} /> Generate
                </button>
                <button className="memphis-btn btn-secondary text-xs">
                  Preview
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
