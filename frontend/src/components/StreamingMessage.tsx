interface Props {
  text: string;
}

export function StreamingMessage({ text }: Props) {
  if (!text) return null;

  return (
    <div className="flex w-full mb-5 justify-start">
      <div className="flex max-w-[80%] gap-3 flex-row">
        {/* Avatar */}
        <div className="shrink-0 mt-1">
          <div
            className="w-7 h-7 rounded-full flex items-center justify-center text-sm animate-pulse-glow"
            style={{
              background: 'rgba(201,168,76,0.15)',
              border: '1px solid rgba(201,168,76,0.35)',
              color: 'var(--color-gold)',
              boxShadow: '0 0 14px rgba(201,168,76,0.15)',
            }}
          >
            ✦
          </div>
        </div>

        {/* Bubble */}
        <div
          className="px-5 py-3.5 font-body text-[15px] leading-relaxed whitespace-pre-wrap relative overflow-hidden"
          style={{
            background: 'var(--color-ai-bubble)',
            borderLeft: '2px solid var(--color-lavender-dim)',
            borderRadius: '20px 20px 20px 4px',
            color: 'var(--color-text-primary)',
          }}
        >
          {text}
          <span
            className="inline-block w-[2px] h-4 ml-1 align-middle animate-pulse"
            style={{ background: 'var(--color-gold)' }}
          />
        </div>
      </div>
    </div>
  );
}
