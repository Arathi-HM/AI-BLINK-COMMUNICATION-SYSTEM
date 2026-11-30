import React from 'react';
import { MousePointer, Play, Keyboard, HelpCircle } from 'lucide-react';

interface SimulationControlsProps {
  mode: 'mouse' | 'auto' | 'keyboard';
  onModeChange: (mode: 'mouse' | 'auto' | 'keyboard') => void;
}

export const SimulationControls: React.FC<SimulationControlsProps> = ({
  mode,
  onModeChange,
}) => {
  const [showHelp, setShowHelp] = React.useState(false);

  return (
    <div className="flex items-center gap-2">
      {/* Mode Selector Buttons */}
      <div className="flex bg-slate-900 p-1 rounded-xl border border-slate-800 shadow-md">
        <button
          onClick={() => onModeChange('mouse')}
          className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
            mode === 'mouse'
              ? 'bg-cyan-500 text-slate-950 shadow-md'
              : 'text-slate-400 hover:text-white'
          }`}
          title="Mouse cursor simulates eye gaze"
        >
          <MousePointer className="w-3.5 h-3.5" />
          <span>Mouse</span>
        </button>

        <button
          onClick={() => onModeChange('auto')}
          className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
            mode === 'auto'
              ? 'bg-cyan-500 text-slate-950 shadow-md'
              : 'text-slate-400 hover:text-white'
          }`}
          title="Automated demo tours cards"
        >
          <Play className="w-3.5 h-3.5" />
          <span>Auto Tour</span>
        </button>

        <button
          onClick={() => onModeChange('keyboard')}
          className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
            mode === 'keyboard'
              ? 'bg-cyan-500 text-slate-950 shadow-md'
              : 'text-slate-400 hover:text-white'
          }`}
          title="Use Arrow keys or 1-6 keys"
        >
          <Keyboard className="w-3.5 h-3.5" />
          <span>Keyboard</span>
        </button>
      </div>

      {/* Help Modal Toggle */}
      <div className="relative">
        <button
          onClick={() => setShowHelp(!showHelp)}
          className="p-2 bg-slate-900 hover:bg-slate-800 text-slate-400 hover:text-cyan-300 rounded-xl border border-slate-800 transition-colors"
          title="Keyboard shortcuts & accessibility guide"
        >
          <HelpCircle className="w-4 h-4" />
        </button>

        {showHelp && (
          <div className="absolute right-0 top-12 w-80 bg-slate-900 border border-cyan-500/50 rounded-2xl p-4 shadow-2xl z-50 text-xs text-slate-200">
            <h4 className="font-extrabold text-cyan-300 text-sm mb-2 flex items-center justify-between">
              <span>Keyboard Shortcuts</span>
              <button
                onClick={() => setShowHelp(false)}
                className="text-slate-400 hover:text-white text-xs"
              >
                ✕
              </button>
            </h4>
            <ul className="space-y-1.5 font-mono text-[11px]">
              <li className="flex justify-between">
                <span className="text-cyan-400">[1] - [4]</span>
                <span>Switch Category</span>
              </li>
              <li className="flex justify-between">
                <span className="text-cyan-400">[Arrow Keys]</span>
                <span>Move Gaze Target</span>
              </li>
              <li className="flex justify-between">
                <span className="text-cyan-400">[SPACE]</span>
                <span>Simulated Blink Select</span>
              </li>
              <li className="flex justify-between">
                <span className="text-cyan-400">[M] / [A] / [K]</span>
                <span>Toggle Simulation Mode</span>
              </li>
              <li className="flex justify-between">
                <span className="text-cyan-400">[S] / [C]</span>
                <span>Speak / Clear Message</span>
              </li>
            </ul>
          </div>
        )}
      </div>
    </div>
  );
};
