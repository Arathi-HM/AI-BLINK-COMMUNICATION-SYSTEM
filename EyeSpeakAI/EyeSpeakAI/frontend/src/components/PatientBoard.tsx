import React, { useState, useEffect, useRef, useCallback } from 'react';
import { CategoryId, CommunicationItem, GazeCoordinates, CaregiverMessage } from '../types/communication';
import { COMMUNICATION_ITEMS } from '../data/communicationItems';
import { CategorySelector } from './CategorySelector';
import { CommunicationCard } from './CommunicationCard';
import { MessageBanner } from './MessageBanner';
import { GazeCursor } from './GazeCursor';
import { GazeTelemetryHUD } from './GazeTelemetryHUD';
import { SimulationControls } from './SimulationControls';

export const PatientBoard: React.FC = () => {
  // --- States ---
  const [activeCategory, setActiveCategory] = useState<CategoryId>('NEEDS');
  const [currentMessage, setCurrentMessage] = useState<CaregiverMessage | null>(null);

  // Gaze & Dwell States
  const [gaze, setGaze] = useState<GazeCoordinates>({
    x: 0.5,
    y: 0.5,
    pixelX: window.innerWidth / 2,
    pixelY: window.innerHeight / 2,
    confidence: 0.95,
    isFixated: true,
    timestamp: Date.now(),
  });

  const [hoveredItemId, setHoveredItemId] = useState<string | null>(null);
  const [dwellProgress, setDwellProgress] = useState<number>(0);
  const [dwellDurationMs, setDwellDurationMs] = useState<number>(1200);
  const [simulationMode, setSimulationMode] = useState<'mouse' | 'auto' | 'keyboard'>('mouse');

  // Audio & Speech
  const audioContextRef = useRef<AudioContext | null>(null);
  const dwellStartTimeRef = useRef<number | null>(null);
  const autoTourIndexRef = useRef<number>(0);

  // Current items filtered by active category
  const filteredItems = COMMUNICATION_ITEMS.filter(
    (item) => item.category === activeCategory
  );

  // Play audio chime on selection
  const playSelectionChime = useCallback((isEmergency = false) => {
    try {
      if (!audioContextRef.current) {
        audioContextRef.current = new (window.AudioContext || (window as any).webkitAudioContext)();
      }
      const ctx = audioContextRef.current;
      if (ctx.state === 'suspended') ctx.resume();

      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.connect(gain);
      gain.connect(ctx.destination);

      if (isEmergency) {
        osc.type = 'sawtooth';
        osc.frequency.setValueAtTime(880, ctx.currentTime);
        osc.frequency.exponentialRampToValueAtTime(440, ctx.currentTime + 0.3);
        gain.gain.setValueAtTime(0.3, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.35);
        osc.start();
        osc.stop(ctx.currentTime + 0.35);
      } else {
        osc.type = 'sine';
        osc.frequency.setValueAtTime(523.25, ctx.currentTime); // C5
        osc.frequency.setValueAtTime(659.25, ctx.currentTime + 0.08); // E5
        gain.gain.setValueAtTime(0.2, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.25);
        osc.start();
        osc.stop(ctx.currentTime + 0.25);
      }
    } catch (e) {
      console.warn('Audio playback not supported:', e);
    }
  }, []);

  // Text-To-Speech Synthesis
  const speakText = useCallback((text: string) => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = 0.95;
      utterance.pitch = 1.0;
      window.speechSynthesis.speak(utterance);
    }
  }, []);

  // Handle Commit Selection of an item
  const handleSelectItem = useCallback(
    (item: CommunicationItem) => {
      const msg: CaregiverMessage = {
        id: `msg-${Date.now()}`,
        text: item.spokenText,
        category: item.category,
        timestamp: new Date().toLocaleTimeString(),
        isEmergency: !!item.isEmergency,
      };

      setCurrentMessage(msg);
      playSelectionChime(item.isEmergency);
      speakText(item.spokenText);

      // Reset dwell timer
      setDwellProgress(0);
      dwellStartTimeRef.current = null;
    },
    [playSelectionChime, speakText]
  );

  // --- Dwell Detection Loop ---
  useEffect(() => {
    let animationFrameId: number;

    const updateDwell = (currentTime: number) => {

      // 1. Find which interactive element contains current gaze coordinates
      const elements = document.querySelectorAll('[data-item-id]');
      let foundTargetId: string | null = null;

      for (let i = 0; i < elements.length; i++) {
        const el = elements[i];
        const rect = el.getBoundingClientRect();
        if (
          gaze.pixelX >= rect.left &&
          gaze.pixelX <= rect.right &&
          gaze.pixelY >= rect.top &&
          gaze.pixelY <= rect.bottom
        ) {
          foundTargetId = el.getAttribute('data-item-id');
          break;
        }
      }

      if (foundTargetId) {
        if (foundTargetId !== hoveredItemId) {
          // Started hovering on a new target
          setHoveredItemId(foundTargetId);
          setDwellProgress(0);
          dwellStartTimeRef.current = currentTime;
        } else if (dwellStartTimeRef.current) {
          // Continued dwelling on same target
          const elapsed = currentTime - dwellStartTimeRef.current;
          const progress = Math.min(1, elapsed / dwellDurationMs);
          setDwellProgress(progress);

          if (progress >= 1.0) {
            // Trigger Dwell Commit!
            if (foundTargetId.startsWith('tab-')) {
              const catId = foundTargetId.replace('tab-', '') as CategoryId;
              setActiveCategory(catId);
              playSelectionChime();
            } else {
              const selectedItem = COMMUNICATION_ITEMS.find(
                (item) => item.id === foundTargetId
              );
              if (selectedItem) {
                handleSelectItem(selectedItem);
              }
            }
            // Reset after commit
            setDwellProgress(0);
            dwellStartTimeRef.current = currentTime + 400; // Brief refractory pause
          }
        }
      } else {
        // Not hovering on any item
        setHoveredItemId(null);
        setDwellProgress(0);
        dwellStartTimeRef.current = null;
      }

      animationFrameId = requestAnimationFrame(updateDwell);
    };

    animationFrameId = requestAnimationFrame(updateDwell);
    return () => cancelAnimationFrame(animationFrameId);
  }, [gaze, hoveredItemId, dwellDurationMs, handleSelectItem, playSelectionChime]);

  // --- Mouse Simulation Listener ---
  useEffect(() => {
    if (simulationMode !== 'mouse') return;

    const handleMouseMove = (e: MouseEvent) => {
      setGaze({
        x: e.clientX / window.innerWidth,
        y: e.clientY / window.innerHeight,
        pixelX: e.clientX,
        pixelY: e.clientY,
        confidence: 0.95,
        isFixated: true,
        timestamp: Date.now(),
      });
    };

    window.addEventListener('mousemove', handleMouseMove);
    return () => window.removeEventListener('mousemove', handleMouseMove);
  }, [simulationMode]);

  // --- Auto-Tour Demo Mode ---
  useEffect(() => {
    if (simulationMode !== 'auto') return;

    const tourInterval = setInterval(() => {
      const cards = document.querySelectorAll('[data-item-id]');
      if (cards.length === 0) return;

      autoTourIndexRef.current = (autoTourIndexRef.current + 1) % cards.length;
      const targetCard = cards[autoTourIndexRef.current];
      const rect = targetCard.getBoundingClientRect();
      const targetX = rect.left + rect.width / 2;
      const targetY = rect.top + rect.height / 2;

      setGaze({
        x: targetX / window.innerWidth,
        y: targetY / window.innerHeight,
        pixelX: targetX,
        pixelY: targetY,
        confidence: 0.98,
        isFixated: true,
        timestamp: Date.now(),
      });
    }, dwellDurationMs + 800);

    return () => clearInterval(tourInterval);
  }, [simulationMode, dwellDurationMs, activeCategory]);

  // --- Keyboard Shortcuts ---
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // 1-4 for Categories
      if (e.key === '1') setActiveCategory('NEEDS');
      else if (e.key === '2') setActiveCategory('HEALTH');
      else if (e.key === '3') setActiveCategory('COMMUNICATION');
      else if (e.key === '4') setActiveCategory('EMERGENCY');
      // Mode switches
      else if (e.key.toLowerCase() === 'm') setSimulationMode('mouse');
      else if (e.key.toLowerCase() === 'a') setSimulationMode('auto');
      else if (e.key.toLowerCase() === 'k') setSimulationMode('keyboard');
      // Actions
      else if (e.key.toLowerCase() === 'c') setCurrentMessage(null);
      else if (e.key.toLowerCase() === 's' && currentMessage) speakText(currentMessage.text);
      // SPACE: Trigger immediate selection on currently focused item
      else if (e.code === 'Space') {
        e.preventDefault();
        if (hoveredItemId) {
          const item = COMMUNICATION_ITEMS.find((it) => it.id === hoveredItemId);
          if (item) handleSelectItem(item);
        }
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [hoveredItemId, currentMessage, handleSelectItem, speakText]);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col justify-between select-none relative overflow-hidden">
      {/* Dynamic Gaze Cursor */}
      <GazeCursor
        gaze={gaze}
        dwellProgress={dwellProgress}
        isDwelling={dwellProgress > 0}
      />

      {/* Top App Header & Controls */}
      <header className="w-full max-w-7xl mx-auto px-4 pt-4 pb-2 flex items-center justify-between gap-4">
        {/* Brand & Prototype Disclaimer */}
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-cyan-500 flex items-center justify-center font-extrabold text-slate-950 text-xl shadow-lg shadow-cyan-500/40">
            👁️
          </div>
          <div>
            <h1 className="text-xl md:text-2xl font-extrabold tracking-tight bg-gradient-to-r from-white via-slate-200 to-cyan-400 bg-clip-text text-transparent">
              EyeSpeakAI
            </h1>
            <p className="text-[11px] text-slate-400 font-medium">
              Assistive Communication Prototype for Locked-In Patients
            </p>
          </div>
        </div>

        {/* Simulation Controls Toolbar */}
        <SimulationControls
          mode={simulationMode}
          onModeChange={setSimulationMode}
        />
      </header>

      {/* Main Content Area */}
      <main className="w-full max-w-7xl mx-auto px-4 flex-1 flex flex-col gap-4 justify-center my-2">
        {/* Active Selected Message Banner */}
        <MessageBanner
          currentMessage={currentMessage}
          onClear={() => setCurrentMessage(null)}
          onSpeak={speakText}
        />

        {/* Category Navigation Tabs */}
        <CategorySelector
          activeCategory={activeCategory}
          onSelectCategory={setActiveCategory}
          hoveredTargetId={hoveredItemId}
          dwellProgress={dwellProgress}
        />

        {/* Communication Items Grid */}
        <div className="grid grid-cols-2 md:grid-cols-3 gap-3 md:gap-5 flex-1 min-h-[380px]">
          {filteredItems.map((item, idx) => (
            <CommunicationCard
              key={item.id}
              item={item}
              isFocused={hoveredItemId === item.id}
              dwellProgress={hoveredItemId === item.id ? dwellProgress : 0}
              onSelect={handleSelectItem}
              shortcutIndex={idx + 1}
            />
          ))}
        </div>
      </main>

      {/* Gaze Telemetry & Dwell Settings HUD */}
      <GazeTelemetryHUD
        gaze={gaze}
        simulationMode={simulationMode}
        dwellDurationMs={dwellDurationMs}
        onDwellDurationChange={setDwellDurationMs}
        onBlinkTrigger={() => {
          if (hoveredItemId) {
            const it = COMMUNICATION_ITEMS.find((item) => item.id === hoveredItemId);
            if (it) handleSelectItem(it);
          }
        }}
      />
    </div>
  );
};
