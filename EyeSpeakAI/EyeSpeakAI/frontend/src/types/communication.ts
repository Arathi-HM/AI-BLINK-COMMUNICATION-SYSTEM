/**
 * Type definitions for EyeSpeakAI Patient Communication Interface.
 */

export type CategoryId = 'NEEDS' | 'HEALTH' | 'COMMUNICATION' | 'EMERGENCY';

export interface CommunicationItem {
  id: string;
  label: string;
  spokenText: string;
  category: CategoryId;
  iconName: string;
  accentColor: string; // Tailwind color class or hex
  isEmergency?: boolean;
}

export interface GazeCoordinates {
  x: number; // Normalized 0.0 to 1.0
  y: number; // Normalized 0.0 to 1.0
  pixelX: number;
  pixelY: number;
  confidence: number;
  isFixated: boolean;
  timestamp: number;
}

export interface DwellState {
  targetId: string | null;
  progress: number; // 0.0 to 1.0 (0% to 100%)
  dwellDurationMs: number; // Target dwell duration (e.g. 1200ms)
  isCompleted: boolean;
}

export interface CaregiverMessage {
  id: string;
  text: string;
  category: CategoryId;
  timestamp: string;
  isEmergency: boolean;
}
