import React from 'react';
import { GazeCoordinates } from '../types/communication';

interface GazeCursorProps {
  gaze: GazeCoordinates;
  dwellProgress?: number;
  isDwelling?: boolean;
}

export const GazeCursor: React.FC<GazeCursorProps> = ({
  gaze,
  dwellProgress = 0,
  isDwelling = false,
}) => {
  const { pixelX, pixelY, isFixated } = gaze;

  // Dynamic cursor color based on fixation and confidence
  const cursorColor = isDwelling
    ? '#00ffaa' // Bright Neon Green when dwelling
    : isFixated
    ? '#00e5ff' // Cyan when steadily fixated
    : '#ffaa00'; // Amber when moving / transiting

  return (
    <div
      className="fixed pointer-events-none z-50 transform -translate-x-1/2 -translate-y-1/2 transition-transform duration-75 ease-out"
      style={{
        left: `${pixelX}px`,
        top: `${pixelY}px`,
      }}
    >
      {/* Outer Pulsing Halo */}
      <div
        className="absolute inset-0 rounded-full animate-ping opacity-30"
        style={{
          width: '44px',
          height: '44px',
          backgroundColor: cursorColor,
          margin: '-22px',
        }}
      />

      {/* Main Reticle Outer Ring */}
      <div
        className="relative flex items-center justify-center rounded-full border-2 shadow-2xl backdrop-blur-sm"
        style={{
          width: '36px',
          height: '36px',
          borderColor: cursorColor,
          backgroundColor: `${cursorColor}22`,
          boxShadow: `0 0 20px ${cursorColor}88`,
        }}
      >
        {/* Crosshair Horizontal Line */}
        <div
          className="absolute w-6 h-0.5 opacity-80"
          style={{ backgroundColor: cursorColor }}
        />
        {/* Crosshair Vertical Line */}
        <div
          className="absolute h-6 w-0.5 opacity-80"
          style={{ backgroundColor: cursorColor }}
        />

        {/* Center Target Dot */}
        <div
          className="w-2.5 h-2.5 rounded-full shadow-md z-10"
          style={{ backgroundColor: '#ffffff' }}
        />
      </div>

      {/* Dwell Progress Ring if dwelling on an empty zone */}
      {dwellProgress > 0 && (
        <div className="absolute -top-7 -right-7 bg-slate-900/90 text-cyan-300 font-mono text-[10px] font-bold px-1.5 py-0.5 rounded border border-cyan-500/40">
          {Math.round(dwellProgress * 100)}%
        </div>
      )}
    </div>
  );
};
