import React from 'react';
import { CommunicationItem } from '../types/communication';
import { DwellProgressRing } from './DwellProgressRing';
import {
  Droplets,
  Utensils,
  Pill,
  Bath,
  Moon,
  BedDouble,
  Zap,
  Activity,
  Wind,
  ThermometerSnowflake,
  ThermometerSun,
  CheckCircle2,
  XCircle,
  HeartHandshake,
  BellRing,
  Users,
  Stethoscope,
  AlertTriangle,
  HelpCircle,
} from 'lucide-react';

interface CommunicationCardProps {
  item: CommunicationItem;
  isFocused: boolean;
  dwellProgress: number; // 0.0 to 1.0
  onSelect: (item: CommunicationItem) => void;
  shortcutIndex?: number;
}

// Icon dictionary mapping iconName string to Lucide component
const ICON_COMPONENTS: Record<string, React.ComponentType<{ className?: string }>> = {
  Droplets,
  Utensils,
  Pill,
  Bath,
  Moon,
  BedDouble,
  Zap,
  Activity,
  Wind,
  ThermometerSnowflake,
  ThermometerSun,
  CheckCircle2,
  XCircle,
  HeartHandshake,
  BellRing,
  Users,
  Stethoscope,
  AlertTriangle,
};

export const CommunicationCard: React.FC<CommunicationCardProps> = ({
  item,
  isFocused,
  dwellProgress,
  onSelect,
  shortcutIndex,
}) => {
  const IconComponent = ICON_COMPONENTS[item.iconName] || HelpCircle;

  // Category specific styles
  const isEmergency = item.isEmergency;

  return (
    <button
      id={`card-${item.id}`}
      data-item-id={item.id}
      onClick={() => onSelect(item)}
      className={`relative w-full h-full min-h-[140px] md:min-h-[170px] flex flex-col items-center justify-center p-5 rounded-2xl transition-all duration-200 outline-none select-none text-left ${
        isEmergency
          ? isFocused
            ? 'bg-rose-600 border-4 border-rose-300 text-white shadow-[0_0_35px_rgba(244,63,94,0.8)] scale-[1.03] animate-pulse'
            : 'bg-gradient-to-br from-rose-950/80 to-rose-900/60 border-2 border-rose-500/80 text-rose-100 hover:bg-rose-900/80 shadow-lg shadow-rose-950/50'
          : isFocused
          ? 'bg-slate-800 border-4 border-cyan-400 text-white shadow-[0_0_30px_rgba(6,182,212,0.6)] scale-[1.03] -translate-y-1'
          : 'bg-slate-900/90 border-2 border-slate-700/80 text-slate-100 hover:bg-slate-800/80 hover:border-slate-500 shadow-lg shadow-black/40'
      }`}
      aria-label={`${item.label}: ${item.spokenText}`}
    >
      {/* Keyboard Shortcut Badge (top-left) */}
      {shortcutIndex !== undefined && (
        <span
          className={`absolute top-2.5 left-3 font-mono text-xs font-semibold px-2 py-0.5 rounded-md border ${
            isFocused
              ? 'bg-cyan-500 text-slate-950 border-cyan-300 font-bold'
              : 'bg-slate-950/60 text-slate-400 border-slate-700'
          }`}
        >
          Key: {shortcutIndex}
        </span>
      )}

      {/* Dwell Progress Ring (top-right) */}
      {isFocused && (
        <div className="absolute top-2.5 right-2.5 z-20">
          <DwellProgressRing
            progress={dwellProgress}
            size={46}
            strokeWidth={4}
            color={isEmergency ? '#ffffff' : '#00ffaa'}
          />
        </div>
      )}

      {/* Card Icon */}
      <div
        className={`mb-2.5 p-3 rounded-2xl transition-transform duration-200 ${
          isEmergency
            ? 'bg-rose-500/20 text-rose-300'
            : isFocused
            ? 'bg-cyan-500/20 text-cyan-300 scale-110'
            : 'bg-slate-800/80 text-slate-300'
        }`}
      >
        <IconComponent className="w-9 h-9 md:w-11 md:h-11" />
      </div>

      {/* Primary Label */}
      <span
        className={`text-xl md:text-2xl lg:text-3xl font-extrabold tracking-wide text-center leading-tight ${
          isEmergency
            ? 'text-white'
            : isFocused
            ? 'text-cyan-200 drop-shadow-[0_0_8px_rgba(6,182,212,0.5)]'
            : 'text-slate-100'
        }`}
      >
        {item.label}
      </span>

      {/* Subtle Spoken Phrase Preview */}
      <span
        className={`mt-1.5 text-xs md:text-sm text-center line-clamp-1 max-w-[90%] font-medium ${
          isEmergency
            ? 'text-rose-200'
            : isFocused
            ? 'text-cyan-300/80'
            : 'text-slate-400'
        }`}
      >
        {item.spokenText}
      </span>
    </button>
  );
};
