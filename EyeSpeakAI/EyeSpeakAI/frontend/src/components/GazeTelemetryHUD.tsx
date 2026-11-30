import React from 'react';
import { GazeCoordinates } from '../types/communication';
import { Eye, Activity, Target, Sliders } from 'lucide-react';

interface GazeTelemetryHUDProps {
  gaze: GazeCoordinates;
  simulationMode: 'mouse' | 'auto' | 'keyboard';
  dwellDurationMs: number;
  onDwellDurationChange: (durationMs: number) => void;
  onBlinkTrigger: () => void;
}

export const GazeTelemetryHUD: React.FC<GazeTelemetryHUDProps> = ({
  gaze,
  simulationMode,
  dwellDurationMs,
  onDwellDurationChange,
  onBlinkTrigger,
}) => {

  const confPct = Math.round(gaze.confidence * 100);
  const confColor =
    confPct >= 80 ? 'text-emerald-400' : confPct >= 50 ? 'text-amber-400' : 'text-rose-400';

  return (
    <footer className="w-full bg-slate-950/95 border-t border-slate-800/80 px-4 py-3 text-slate-300 text-xs backdrop-blur-md">
      <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-3">
        {/* Left: Gaze & Fixation Status */}
        <div className="flex items-center gap-4 flex-wrap">
          {/* Gaze Status */}
          <div className="flex items-center gap-2 bg-slate-900 px-3 py-1.5 rounded-lg border border-slate-800">
            <Eye className="w-4 h-4 text-cyan-400" />
            <span className="font-mono text-slate-400">Gaze (Norm):</span>
            <span className="font-mono font-bold text-cyan-300">
              X={gaze.x.toFixed(2)}, Y={gaze.y.toFixed(2)}
            </span>
          </div>

          {/* Confidence */}
          <div className="flex items-center gap-2 bg-slate-900 px-3 py-1.5 rounded-lg border border-slate-800">
            <Activity className="w-4 h-4 text-amber-400" />
            <span className="font-mono text-slate-400">Confidence:</span>
            <span className={`font-mono font-bold ${confColor}`}>{confPct}%</span>
          </div>

          {/* Fixation State */}
          <div className="flex items-center gap-2 bg-slate-900 px-3 py-1.5 rounded-lg border border-slate-800">
            <Target className="w-4 h-4 text-emerald-400" />
            <span className="font-mono text-slate-400">Fixation:</span>
            <span
              className={`font-mono font-bold uppercase ${
                gaze.isFixated ? 'text-emerald-300' : 'text-amber-400'
              }`}
            >
              {gaze.isFixated ? 'FIXATED (Stable)' : 'TRANSITING'}
            </span>
          </div>
        </div>

        {/* Right: Simulation & Dwell Controls */}
        <div className="flex items-center gap-3 flex-wrap">
          {/* Dwell Slider */}
          <div className="flex items-center gap-2 bg-slate-900 px-3 py-1.5 rounded-lg border border-slate-800">
            <Sliders className="w-3.5 h-3.5 text-slate-400" />
            <span className="text-slate-400">Dwell:</span>
            <input
              type="range"
              min="600"
              max="2500"
              step="100"
              value={dwellDurationMs}
              onChange={(e) => onDwellDurationChange(Number(e.target.value))}
              className="w-20 accent-cyan-400 cursor-pointer h-1.5 bg-slate-700 rounded-lg"
            />
            <span className="font-mono font-bold text-cyan-300">
              {(dwellDurationMs / 1000).toFixed(1)}s
            </span>
          </div>

          {/* Simulated Blink Trigger */}
          <button
            onClick={onBlinkTrigger}
            className="px-3 py-1.5 bg-indigo-600/80 hover:bg-indigo-500 text-white font-bold rounded-lg border border-indigo-400/40 text-xs shadow-md active:scale-95 transition-all"
            title="Simulate intentional blink selection"
          >
            [SPACE] Blink Select
          </button>

          {/* Simulation Mode Badge */}
          <div className="bg-cyan-950/80 text-cyan-300 border border-cyan-800 px-2.5 py-1 rounded-md font-mono text-[11px] font-semibold">
            Mode: {simulationMode.toUpperCase()}
          </div>
        </div>
      </div>
    </footer>
  );
};
