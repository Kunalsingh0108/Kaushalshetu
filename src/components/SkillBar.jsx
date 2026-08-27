import React from 'react';

export default function SkillBar({ name, value, maxValue = 100, color = '#12B3A4', suffix = '%', showValue = true, height = 28 }) {
  const percentage = Math.min((value / maxValue) * 100, 100);

  return (
    <div className="mb-3">
      <div className="flex items-center justify-between mb-1">
        <span className="text-sm font-bold font-dm text-ink">{name}</span>
        {showValue && (
          <span className="text-sm font-bold font-bricolage text-ink">{value}{suffix}</span>
        )}
      </div>
      <div
        className="w-full border-2 border-ink overflow-hidden"
        style={{ height, borderRadius: 6 }}
      >
        <div
          className="h-full transition-all duration-700 ease-out"
          style={{
            width: `${percentage}%`,
            backgroundColor: color,
          }}
        />
      </div>
    </div>
  );
}
