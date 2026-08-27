import React from 'react';

// Memphis decorative shapes - used as background decoration
export function MemphisTriangle({ color = '#FF5B57', size = 40, className = '' }) {
  return (
    <svg width={size} height={size} viewBox="0 0 40 40" fill="none" className={className} style={{ pointerEvents: 'none' }}>
      <polygon points="20,4 36,36 4,36" fill={color} stroke="#17140D" strokeWidth="3" />
    </svg>
  );
}

export function MemphisCircle({ color = '#FFC531', size = 40, className = '', dotted = false }) {
  return (
    <svg width={size} height={size} viewBox="0 0 40 40" fill="none" className={className} style={{ pointerEvents: 'none' }}>
      {dotted ? (
        <>
          <circle cx="12" cy="12" r="4" fill={color} stroke="#17140D" strokeWidth="2" />
          <circle cx="28" cy="12" r="4" fill={color} stroke="#17140D" strokeWidth="2" />
          <circle cx="12" cy="28" r="4" fill={color} stroke="#17140D" strokeWidth="2" />
          <circle cx="28" cy="28" r="4" fill={color} stroke="#17140D" strokeWidth="2" />
          <circle cx="20" cy="20" r="4" fill={color} stroke="#17140D" strokeWidth="2" />
        </>
      ) : (
        <circle cx="20" cy="20" r="16" fill={color} stroke="#17140D" strokeWidth="3" />
      )}
    </svg>
  );
}

export function MemphisPlus({ color = '#6B5BE6', size = 36, className = '' }) {
  return (
    <svg width={size} height={size} viewBox="0 0 36 36" fill="none" className={className} style={{ pointerEvents: 'none' }}>
      <rect x="14" y="2" width="8" height="32" rx="2" fill={color} stroke="#17140D" strokeWidth="3" />
      <rect x="2" y="14" width="32" height="8" rx="2" fill={color} stroke="#17140D" strokeWidth="3" />
    </svg>
  );
}

export function MemphisHalfCircle({ color = '#FFC531', size = 40, className = '' }) {
  return (
    <svg width={size} height={size / 2} viewBox="0 0 40 20" fill="none" className={className} style={{ pointerEvents: 'none' }}>
      <path d="M0,20 A20,20 0 0,1 40,20" fill={color} stroke="#17140D" strokeWidth="3" />
    </svg>
  );
}

export function MemphisQuarterArc({ color = '#12B3A4', size = 40, className = '' }) {
  return (
    <svg width={size} height={size} viewBox="0 0 40 40" fill="none" className={className} style={{ pointerEvents: 'none' }}>
      <path d="M4,4 A36,36 0 0,1 40,40" fill="none" stroke={color} strokeWidth="6" strokeLinecap="round" />
    </svg>
  );
}

export function MemphisSquiggle({ color = '#17140D', size = 60, className = '' }) {
  return (
    <svg width={size} height={size * 0.4} viewBox="0 0 60 24" fill="none" className={className} style={{ pointerEvents: 'none' }}>
      <path d="M2,12 C10,2 14,22 22,12 C30,2 34,22 42,12 C50,2 54,22 58,12" fill="none" stroke={color} strokeWidth="3" strokeLinecap="round" />
    </svg>
  );
}

export function MemphisZigzag({ color = '#3AA0FF', size = 50, className = '' }) {
  return (
    <svg width={size} height={size * 0.4} viewBox="0 0 50 20" fill="none" className={className} style={{ pointerEvents: 'none' }}>
      <polyline points="2,18 10,2 18,18 26,2 34,18 42,2 50,18" fill="none" stroke={color} strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export function MemphisDot({ color = '#12B3A4', size = 12, className = '' }) {
  return (
    <svg width={size} height={size} viewBox="0 0 12 12" fill="none" className={className} style={{ pointerEvents: 'none' }}>
      <circle cx="6" cy="6" r="5" fill={color} stroke="#17140D" strokeWidth="2" />
    </svg>
  );
}

// Composite decorative clusters for page sections
export function DashboardDecorations() {
  return (
    <div className="absolute inset-0 overflow-hidden pointer-events-none" style={{ zIndex: 0 }}>
      <div className="absolute -top-2 -right-2 animate-drift">
        <MemphisTriangle color="#FF5B57" size={32} />
      </div>
      <div className="absolute top-16 -left-4 animate-sway" style={{ animationDelay: '2s' }}>
        <MemphisQuarterArc color="#12B3A4" size={36} />
      </div>
      <div className="absolute bottom-8 right-12 animate-bob" style={{ animationDelay: '1s' }}>
        <MemphisPlus color="#6B5BE6" size={28} />
      </div>
      <div className="absolute top-4 left-1/3 animate-drift" style={{ animationDelay: '5s' }}>
        <MemphisDot color="#FFC531" size={10} />
      </div>
      <div className="absolute bottom-4 right-1/3 animate-sway" style={{ animationDelay: '3s' }}>
        <MemphisZigzag color="#3AA0FF" size={40} />
      </div>
    </div>
  );
}

export function SkillGapDecorations() {
  return (
    <div className="absolute inset-0 overflow-hidden pointer-events-none" style={{ zIndex: 0 }}>
      <div className="absolute -top-1 -right-3 animate-drift">
        <MemphisCircle color="#6B5BE6" size={30} />
      </div>
      <div className="absolute bottom-12 -left-3 animate-sway" style={{ animationDelay: '4s' }}>
        <MemphisTriangle color="#FFC531" size={28} />
      </div>
      <div className="absolute top-1/2 -right-2 animate-bob" style={{ animationDelay: '2s' }}>
        <MemphisHalfCircle color="#12B3A4" size={30} />
      </div>
    </div>
  );
}

export function AIDecorations() {
  return (
    <div className="absolute inset-0 overflow-hidden pointer-events-none" style={{ zIndex: 0 }}>
      <div className="absolute -top-2 left-8 animate-drift">
        <MemphisPlus color="#6B5BE6" size={24} />
      </div>
      <div className="absolute bottom-4 right-4 animate-bob" style={{ animationDelay: '1.5s' }}>
        <MemphisDot color="#FFC531" size={8} />
      </div>
    </div>
  );
}
