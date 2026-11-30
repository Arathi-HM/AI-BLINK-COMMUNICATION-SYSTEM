import React from 'react';
import { Volume2, Trash2, Copy, Check, AlertOctagon } from 'lucide-react';
import { CaregiverMessage } from '../types/communication';

interface MessageBannerProps {
  currentMessage: CaregiverMessage | null;
  onClear: () => void;
  onSpeak: (text: string) => void;
}

export const MessageBanner: React.FC<MessageBannerProps> = ({
  currentMessage,
  onClear,
  onSpeak,
}) => {
  const [copied, setCopied] = React.useState(false);

  const handleCopy = () => {
    if (!currentMessage) return;
    navigator.clipboard.writeText(currentMessage.text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const isEmergency = currentMessage?.isEmergency;

  return (
    <div
      className={`w-full p-4 md:p-6 rounded-2xl border-2 transition-all duration-300 backdrop-blur-md shadow-2xl ${
        isEmergency
          ? 'bg-rose-950/90 border-rose-500 shadow-rose-900/50 animate-pulse'
          : currentMessage
          ? 'bg-slate-900/95 border-cyan-500/80 shadow-cyan-950/40'
          : 'bg-slate-950/70 border-slate-800 shadow-black/50'
      }`}
    >
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        {/* Left: Message Content */}
        <div className="flex items-center gap-4 min-w-0 flex-1">
          <div
            className={`p-3 rounded-xl flex-shrink-0 ${
              isEmergency
                ? 'bg-rose-600 text-white animate-bounce'
                : currentMessage
                ? 'bg-cyan-500/20 text-cyan-300'
                : 'bg-slate-800 text-slate-500'
            }`}
          >
            {isEmergency ? (
              <AlertOctagon className="w-8 h-8" />
            ) : (
              <Volume2 className="w-8 h-8" />
            )}
          </div>

          <div className="flex flex-col min-w-0">
            <span
              className={`font-mono text-xs uppercase tracking-wider font-bold ${
                isEmergency
                  ? 'text-rose-400'
                  : currentMessage
                  ? 'text-cyan-400'
                  : 'text-slate-500'
              }`}
            >
              {isEmergency
                ? '🚨 HIGH PRIORITY EMERGENCY ALERT'
                : currentMessage
                ? `ACTIVE MESSAGE • [${currentMessage.category}]`
                : 'READY FOR GAZE SELECTION'}
            </span>

            <p
              className={`text-2xl md:text-3xl lg:text-4xl font-extrabold tracking-tight truncate leading-tight ${
                isEmergency
                  ? 'text-rose-100 drop-shadow-[0_0_12px_rgba(244,63,94,0.8)]'
                  : currentMessage
                  ? 'text-white'
                  : 'text-slate-500 italic'
              }`}
            >
              {currentMessage
                ? currentMessage.text
                : 'Look at any item to speak...'}
            </p>
          </div>
        </div>

        {/* Right: Actions */}
        {currentMessage && (
          <div className="flex items-center gap-2.5 flex-shrink-0 self-end md:self-center">
            {/* Speak Again */}
            <button
              onClick={() => onSpeak(currentMessage.text)}
              className="flex items-center gap-2 px-4 py-2.5 bg-cyan-600 hover:bg-cyan-500 text-slate-950 font-bold rounded-xl shadow-lg transition-transform active:scale-95"
              aria-label="Speak message again"
            >
              <Volume2 className="w-5 h-5" />
              <span>Speak</span>
            </button>

            {/* Copy */}
            <button
              onClick={handleCopy}
              className="p-2.5 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-xl border border-slate-700 transition-colors"
              aria-label="Copy text"
              title="Copy text"
            >
              {copied ? <Check className="w-5 h-5 text-emerald-400" /> : <Copy className="w-5 h-5" />}
            </button>

            {/* Clear */}
            <button
              onClick={onClear}
              className="p-2.5 bg-slate-800 hover:bg-rose-950 hover:text-rose-400 text-slate-400 rounded-xl border border-slate-700 transition-colors"
              aria-label="Clear active message"
              title="Clear message"
            >
              <Trash2 className="w-5 h-5" />
            </button>
          </div>
        )}
      </div>
    </div>
  );
};
