import React from 'react';

export default function ChartCard({ title, subtitle, children, className = '', actions }) {
  return (
    <div className={`memphis-card-static p-6 ${className}`}>
      <div className="flex items-start justify-between mb-4">
        <div>
          {title && (
            <h3 className="font-bricolage font-extrabold text-xl text-ink mb-1">
              {title}
            </h3>
          )}
          {subtitle && (
            <p className="text-sm text-ink/50 font-dm">{subtitle}</p>
          )}
        </div>
        {actions && <div className="flex gap-2">{actions}</div>}
      </div>
      {children}
    </div>
  );
}
