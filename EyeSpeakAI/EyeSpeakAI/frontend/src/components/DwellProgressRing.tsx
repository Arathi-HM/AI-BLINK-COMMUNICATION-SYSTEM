import React from 'react';

interface DwellProgressRingProps {
  progress: number; // 0.0 to 1.0
  size?: number; // Pixel diameter
  strokeWidth?: number;
  color?: string;
  className?: string;
}

export const DwellProgressRing: React.FC<DwellProgressRingProps> = ({
  progress,
  size = 56,
  strokeWidth = 4,
  color = '#00ffaa',
  className = '',
}) => {
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const clampedProgress = Math.max(0, Math.min(1, progress));
  const strokeDashoffset = circumference - clampedProgress * circumference;

  if (clampedProgress <= 0) return null;

  return (
    <div
      className={`relative flex items-center justify-center pointer-events-none ${className}`}
      style={{ width: size, height: size }}
    >
      <svg className="w-full h-full transform -rotate-90" viewBox={`0 0 ${size} ${size}`}>
        {/* Background Track */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke="rgba(255, 255, 255, 0.15)"
          strokeWidth={strokeWidth}
          fill="none"
        />
        {/* Animated Progress Ring */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={color}
          strokeWidth={strokeWidth}
          strokeDasharray={circumference}
          strokeDashoffset={strokeDashoffset}
          strokeLinecap="round"
          fill="none"
          style={{
            transition: 'stroke-dashoffset 40ms linear',
          }}
        />
      </svg>
      {/* Percentage Center Text */}
      <span
        className="absolute font-mono font-bold text-xs"
        style={{ color }}
      >
        {Math.round(clampedProgress * 100)}%
      </span>
    </div>
  );
};
