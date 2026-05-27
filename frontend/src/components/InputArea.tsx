import React, { useRef, useEffect } from 'react';
import { Send } from 'lucide-react';

interface Props {
  value: string;
  onChange: (v: string) => void;
  onSend: () => void;
  disabled: boolean;
}

export function InputArea({ value, onChange, onSend, disabled }: Props) {
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // Auto-resize textarea
  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${Math.min(el.scrollHeight, 120)}px`;
  }, [value]);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      onSend();
    }
  };

  return (
    <div
      className="shrink-0 border-t px-4 py-3"
      style={{ borderColor: 'var(--color-border)', background: 'rgba(5,3,15,0.85)' }}
    >
      {/* Disclaimer */}
      <p
        className="text-center font-body mb-2"
        style={{ fontSize: '11px', color: 'var(--color-text-muted)' }}
      >
        Aradhana offers guidance for reflection, not medical, legal, or financial advice.
      </p>

      {/* Input row */}
      <div className="relative max-w-3xl mx-auto">
        <textarea
          ref={textareaRef}
          id="chat-input"
          value={value}
          onChange={(e) => onChange(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask about your chart, transits, or path ahead..."
          rows={1}
          className="w-full glass-card py-3 pl-5 pr-14 font-body text-sm resize-none
                     placeholder:font-body overflow-hidden focus:outline-none"
          style={{
            color: 'var(--color-text-primary)',
            minHeight: '48px',
            maxHeight: '120px',
          }}
        />

        <button
          id="send-btn"
          onClick={onSend}
          disabled={disabled || !value.trim()}
          className="absolute right-2 top-1/2 -translate-y-1/2 p-2 rounded-input
                     transition-all duration-300
                     disabled:opacity-30 disabled:cursor-not-allowed"
          style={{
            background: disabled || !value.trim() ? 'transparent' : 'var(--color-gold)',
            color: disabled || !value.trim() ? 'var(--color-text-muted)' : 'var(--color-void)',
          }}
        >
          <Send className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
