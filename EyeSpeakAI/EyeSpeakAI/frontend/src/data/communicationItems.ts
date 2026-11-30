import { CategoryId, CommunicationItem } from '../types/communication';

export interface CategoryMetadata {
  id: CategoryId;
  label: string;
  badgeColor: string;
  activeBg: string;
  borderColor: string;
  icon: string;
}

export const CATEGORIES: CategoryMetadata[] = [
  {
    id: 'NEEDS',
    label: 'Daily Needs',
    badgeColor: 'bg-sky-500/20 text-sky-300 border-sky-500/40',
    activeBg: 'bg-sky-600 text-white shadow-lg shadow-sky-500/30 border-sky-400',
    borderColor: 'border-sky-500/50',
    icon: '💧',
  },
  {
    id: 'HEALTH',
    label: 'Physical Health',
    badgeColor: 'bg-amber-500/20 text-amber-300 border-amber-500/40',
    activeBg: 'bg-amber-600 text-white shadow-lg shadow-amber-500/30 border-amber-400',
    borderColor: 'border-amber-500/50',
    icon: '🩺',
  },
  {
    id: 'COMMUNICATION',
    label: 'Quick Speech',
    badgeColor: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40',
    activeBg: 'bg-emerald-600 text-white shadow-lg shadow-emerald-500/30 border-emerald-400',
    borderColor: 'border-emerald-500/50',
    icon: '💬',
  },
  {
    id: 'EMERGENCY',
    label: 'Emergency Alert',
    badgeColor: 'bg-rose-500/20 text-rose-300 border-rose-500/40',
    activeBg: 'bg-rose-600 text-white shadow-lg shadow-rose-500/40 border-rose-400',
    borderColor: 'border-rose-500/60',
    icon: '🚨',
  },
];

export const COMMUNICATION_ITEMS: CommunicationItem[] = [
  // --- NEEDS ---
  {
    id: 'need-water',
    label: 'Water',
    spokenText: 'I would like some water to drink, please.',
    category: 'NEEDS',
    iconName: 'Droplets',
    accentColor: 'border-sky-500 text-sky-400 hover:bg-sky-950/40',
  },
  {
    id: 'need-food',
    label: 'Food',
    spokenText: 'I am feeling hungry. I would like some food.',
    category: 'NEEDS',
    iconName: 'Utensils',
    accentColor: 'border-sky-500 text-sky-400 hover:bg-sky-950/40',
  },
  {
    id: 'need-medicine',
    label: 'Medicine',
    spokenText: 'It is time for my medicine, please.',
    category: 'NEEDS',
    iconName: 'Pill',
    accentColor: 'border-sky-500 text-sky-400 hover:bg-sky-950/40',
  },
  {
    id: 'need-washroom',
    label: 'Washroom',
    spokenText: 'I need assistance going to the washroom.',
    category: 'NEEDS',
    iconName: 'Bath',
    accentColor: 'border-sky-500 text-sky-400 hover:bg-sky-950/40',
  },
  {
    id: 'need-sleep',
    label: 'Sleep',
    spokenText: 'I am tired and would like to sleep.',
    category: 'NEEDS',
    iconName: 'Moon',
    accentColor: 'border-sky-500 text-sky-400 hover:bg-sky-950/40',
  },
  {
    id: 'need-pillow',
    label: 'Pillow',
    spokenText: 'Please help me adjust my pillow and head posture.',
    category: 'NEEDS',
    iconName: 'BedDouble',
    accentColor: 'border-sky-500 text-sky-400 hover:bg-sky-950/40',
  },

  // --- HEALTH ---
  {
    id: 'health-pain',
    label: 'Pain',
    spokenText: 'I am experiencing pain.',
    category: 'HEALTH',
    iconName: 'Zap',
    accentColor: 'border-amber-500 text-amber-400 hover:bg-amber-950/40',
  },
  {
    id: 'health-uncomfortable',
    label: 'Uncomfortable',
    spokenText: 'I feel uncomfortable in this position.',
    category: 'HEALTH',
    iconName: 'Activity',
    accentColor: 'border-amber-500 text-amber-400 hover:bg-amber-950/40',
  },
  {
    id: 'health-breathing',
    label: 'Breathing difficulty',
    spokenText: 'I am having difficulty breathing.',
    category: 'HEALTH',
    iconName: 'Wind',
    accentColor: 'border-amber-500 text-amber-400 hover:bg-amber-950/40',
  },
  {
    id: 'health-cold',
    label: 'Feeling cold',
    spokenText: 'I am feeling cold. Please provide a blanket.',
    category: 'HEALTH',
    iconName: 'ThermometerSnowflake',
    accentColor: 'border-amber-500 text-amber-400 hover:bg-amber-950/40',
  },
  {
    id: 'health-hot',
    label: 'Feeling hot',
    spokenText: 'I am feeling too warm.',
    category: 'HEALTH',
    iconName: 'ThermometerSun',
    accentColor: 'border-amber-500 text-amber-400 hover:bg-amber-950/40',
  },

  // --- COMMUNICATION ---
  {
    id: 'comm-yes',
    label: 'Yes',
    spokenText: 'Yes.',
    category: 'COMMUNICATION',
    iconName: 'CheckCircle2',
    accentColor: 'border-emerald-500 text-emerald-400 hover:bg-emerald-950/40',
  },
  {
    id: 'comm-no',
    label: 'No',
    spokenText: 'No.',
    category: 'COMMUNICATION',
    iconName: 'XCircle',
    accentColor: 'border-emerald-500 text-emerald-400 hover:bg-emerald-950/40',
  },
  {
    id: 'comm-help',
    label: 'Help',
    spokenText: 'Please come here and help me.',
    category: 'COMMUNICATION',
    iconName: 'HeartHandshake',
    accentColor: 'border-emerald-500 text-emerald-400 hover:bg-emerald-950/40',
  },
  {
    id: 'comm-caregiver',
    label: 'Call caregiver',
    spokenText: 'Please notify the caregiver to come to my room.',
    category: 'COMMUNICATION',
    iconName: 'BellRing',
    accentColor: 'border-emerald-500 text-emerald-400 hover:bg-emerald-950/40',
  },
  {
    id: 'comm-family',
    label: 'Call family',
    spokenText: 'I would like to speak with my family, please.',
    category: 'COMMUNICATION',
    iconName: 'Users',
    accentColor: 'border-emerald-500 text-emerald-400 hover:bg-emerald-950/40',
  },
  {
    id: 'comm-doctor',
    label: 'Doctor',
    spokenText: 'Please request the doctor to examine me.',
    category: 'COMMUNICATION',
    iconName: 'Stethoscope',
    accentColor: 'border-emerald-500 text-emerald-400 hover:bg-emerald-950/40',
  },

  // --- EMERGENCY ---
  {
    id: 'emergency-urgent',
    label: 'EMERGENCY',
    spokenText: 'EMERGENCY! I NEED IMMEDIATE ASSISTANCE RIGHT NOW!',
    category: 'EMERGENCY',
    iconName: 'AlertTriangle',
    accentColor: 'border-rose-500 bg-rose-950/50 text-rose-300',
    isEmergency: true,
  },
];
