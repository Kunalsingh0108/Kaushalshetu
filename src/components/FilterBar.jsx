import React from 'react';

export default function FilterBar({ filters, activeFilters, onFilterChange }) {
  return (
    <div className="flex flex-wrap items-center gap-3">
      {filters.map((filter) => (
        <button
          key={filter.value}
          onClick={() => onFilterChange(filter.value)}
          className={`memphis-chip cursor-pointer transition-all duration-150 ${
            activeFilters.includes(filter.value)
              ? 'bg-ink text-white border-ink'
              : 'bg-white text-ink border-ink hover:translate-x-[1px] hover:translate-y-[1px]'
          }`}
          style={{
            boxShadow: activeFilters.includes(filter.value) ? 'none' : '3px 3px 0 #17140D',
          }}
        >
          {filter.icon && <span className="mr-1">{filter.icon}</span>}
          {filter.label}
        </button>
      ))}
    </div>
  );
}
