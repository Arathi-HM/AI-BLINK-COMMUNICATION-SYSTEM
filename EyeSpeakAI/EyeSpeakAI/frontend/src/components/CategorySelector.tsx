import React from 'react';
import { CategoryId } from '../types/communication';
import { CATEGORIES } from '../data/communicationItems';
import { DwellProgressRing } from './DwellProgressRing';

interface CategorySelectorProps {
  activeCategory: CategoryId;
  onSelectCategory: (category: CategoryId) => void;
  hoveredTargetId?: string | null;
  dwellProgress?: number;
}

export const CategorySelector: React.FC<CategorySelectorProps> = ({
  activeCategory,
  onSelectCategory,
  hoveredTargetId,
  dwellProgress = 0,
}) => {
  return (
    <nav
      className="w-full grid grid-cols-2 md:grid-cols-4 gap-2.5 md:gap-4 p-2 bg-slate-900/90 rounded-2xl border border-slate-800 backdrop-blur-md shadow-xl"
      aria-label="Communication Categories"
    >
      {CATEGORIES.map((cat, idx) => {
        const isActive = activeCategory === cat.id;
        const isHovered = hoveredTargetId === `tab-${cat.id}`;
        const isEmergency = cat.id === 'EMERGENCY';

        return (
          <button
            key={cat.id}
            id={`tab-${cat.id}`}
            data-item-id={`tab-${cat.id}`}
            onClick={() => onSelectCategory(cat.id)}
            className={`relative flex items-center justify-center gap-3 px-4 py-3 md:py-4 rounded-xl font-extrabold text-base md:text-lg transition-all duration-200 select-none outline-none ${
              isActive
                ? cat.activeBg
                : isHovered
                ? 'bg-slate-800 border-2 border-cyan-400 text-white shadow-md'
                : 'bg-slate-950/80 border border-slate-800 text-slate-300 hover:bg-slate-800 hover:text-white'
            } ${isEmergency && !isActive ? 'border-rose-900/60 text-rose-300 hover:border-rose-500' : ''}`}
          >
            {/* Shortcut Badge */}
            <span
              className={`font-mono text-xs px-1.5 py-0.5 rounded border ${
                isActive
                  ? 'bg-black/30 border-white/30 text-white'
                  : 'bg-slate-900 border-slate-700 text-slate-400'
              }`}
            >
              {idx + 1}
            </span>

            {/* Icon & Label */}
            <span className="text-xl">{cat.icon}</span>
            <span className="tracking-wide truncate">{cat.label}</span>

            {/* Dwell Progress Indicator on Tab */}
            {isHovered && !isActive && (
              <div className="absolute right-2 top-1/2 -translate-y-1/2">
                <DwellProgressRing
                  progress={dwellProgress}
                  size={32}
                  strokeWidth={3}
                  color="#00ffaa"
                />
              </div>
            )}
          </button>
        );
      })}
    </nav>
  );
};
