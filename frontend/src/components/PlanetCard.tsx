interface Props {
  glyph: string;
  label: string;
  sign: string;
  detail?: string;
}

export function PlanetCard({ glyph, label, sign, detail }: Props) {
  return (
    <div
      className="glass-card px-3 py-2.5 grid items-center gap-3"
      style={{ 
        borderLeft: '2px solid var(--color-gold-dim)',
        gridTemplateColumns: '24px 1fr auto'
      }}
    >
      <div className="flex justify-center text-lg leading-none" style={{ color: 'var(--color-gold)' }}>
        {glyph}
      </div>
      <div className="min-w-0 flex flex-col justify-center">
        <p
          className="font-body text-[11px] font-medium uppercase tracking-widest leading-none mb-0.5"
          style={{ color: 'var(--color-text-muted)' }}
        >
          {label}
        </p>
        <p
          className="font-body text-sm font-medium leading-snug"
          style={{ color: 'var(--color-text-primary)' }}
        >
          {sign}
        </p>
      </div>
      {detail && (
        <div 
          className="font-body text-xs leading-snug text-right"
          style={{ color: 'var(--color-text-secondary)', maxWidth: '90px' }}
        >
          {detail}
        </div>
      )}
    </div>
  );
}
