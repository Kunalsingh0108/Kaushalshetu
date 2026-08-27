import React from 'react';

export default function HealthBadge({ score, size = 'default' }) {
  let status, colorClass, bgClass;

  if (score >= 75) {
    status = 'Healthy';
    colorClass = 'text-teal';
    bgClass = 'bg-teal/10 border-teal';
  } else if (score >= 55) {
    status = 'Needs Attention';
    colorClass = 'text-mustard-dark';
    bgClass = 'bg-mustard/10 border-mustard';
  } else {
    status = 'Critical';
    colorClass = 'text-coral';
    bgClass = 'bg-coral/10 border-coral';
  }

  if (size === 'large') {
    return (
      <div className="flex items-center gap-4">
        <div
          className={`w-20 h-20 rounded-xl border-3 border-ink flex items-center justify-center font-bricolage font-extrabold text-3xl ${colorClass}`}
          style={{
            background: score >= 75 ? '#d4f5f2' : score >= 55 ? '#fff3d1' : '#ffe0df',
          }}
        >
          {score}
        </div>
        <div>
          <div className={`memphis-chip ${score >= 75 ? 'chip-healthy' : score >= 55 ? 'chip-attention' : 'chip-critical'}`}>
            {status}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className={`memphis-chip ${score >= 75 ? 'chip-healthy' : score >= 55 ? 'chip-attention' : 'chip-critical'}`}>
      {status}
    </div>
  );
}
