import { useAppStore } from '../store';
import { PlanetCard } from './PlanetCard';

const SIGN_INTERPRETATIONS: Record<string, Record<string, string>> = {
  sun: {
    Aries: 'Bold, pioneering spirit',
    Taurus: 'Grounded, sensual nature',
    Gemini: 'Curious, communicative mind',
    Cancer: 'Nurturing, intuitive soul',
    Leo: 'Confident, radiant presence',
    Virgo: 'Analytical, service-oriented',
    Libra: 'Harmonious, relationship-focused',
    Scorpio: 'Intense, transformative power',
    Sagittarius: 'Adventurous, philosophical',
    Capricorn: 'Ambitious, disciplined drive',
    Aquarius: 'Innovative, humanitarian vision',
    Pisces: 'Imaginative, empathic depth',
  },
  moon: {
    Aries: 'Emotionally bold and direct',
    Taurus: 'Seeks comfort and stability',
    Gemini: 'Mentally restless emotions',
    Cancer: 'Deeply nurturing instincts',
    Leo: 'Warm, dramatic feelings',
    Virgo: 'Practical emotional needs',
    Libra: 'Craves balance and peace',
    Scorpio: 'Intensely private feelings',
    Sagittarius: 'Optimistic, free-spirited',
    Capricorn: 'Reserved, resilient heart',
    Aquarius: 'Emotionally detached thinker',
    Pisces: 'Deeply empathic and fluid',
  },
};

export function ChatSidebar() {
  const chartData = useAppStore((s) => s.chartData);
  const birthDetails = useAppStore((s) => s.birthDetails);

  if (!chartData && !birthDetails) return null;

  return (
    <aside
      className="w-[240px] shrink-0 hidden lg:flex flex-col gap-4 p-4 overflow-y-auto
                 border-r"
      style={{
        borderColor: 'var(--color-border)',
        background: 'rgba(10,6,24,0.6)',
      }}
    >
      {/* Name & birth info */}
      {birthDetails && (
        <div className="mb-2">
          {birthDetails.name && (
            <p
              className="font-heading text-lg font-light"
              style={{ color: 'var(--color-gold)' }}
            >
              {birthDetails.name}
            </p>
          )}
          <p className="font-body text-xs" style={{ color: 'var(--color-text-muted)' }}>
            {birthDetails.date}
            {birthDetails.time ? ` · ${birthDetails.time}` : ''}
            {birthDetails.place ? ` · ${birthDetails.place}` : ''}
          </p>
        </div>
      )}

      {chartData ? (
        <>
          {/* Key placements */}
          <p
            className="font-body text-[10px] font-medium uppercase tracking-[0.15em]"
            style={{ color: 'var(--color-text-muted)' }}
          >
            Key Placements
          </p>

          <div className="grid grid-cols-1 gap-2">
            {chartData.sun && (
              <PlanetCard
                glyph="☀"
                label="Sun"
                sign={chartData.sun.sign}
                detail={SIGN_INTERPRETATIONS.sun[chartData.sun.sign]}
              />
            )}
            {chartData.moon && (
              <PlanetCard
                glyph="☽"
                label="Moon"
                sign={chartData.moon.sign}
                detail={SIGN_INTERPRETATIONS.moon[chartData.moon.sign]}
              />
            )}
            {chartData.ascendant_available !== false && chartData.rising && (
              <PlanetCard glyph="↑" label="Rising" sign={chartData.rising.sign} />
            )}
          </div>

          {/* Additional planets */}
          {chartData.planets && Object.keys(chartData.planets).length > 0 && (
            <>
              <p
                className="mt-3 font-body text-[10px] font-medium uppercase tracking-[0.15em]"
                style={{ color: 'var(--color-text-muted)' }}
              >
                Planets
              </p>
              <div className="grid grid-cols-1 gap-2">
                {Object.entries(chartData.planets).map(([name, info]) => (
                  <PlanetCard
                    key={name}
                    glyph="⬡"
                    label={name}
                    sign={chartData.houses_available !== false ? `${info.sign} · House ${info.house}` : info.sign}
                  />
                ))}
              </div>
            </>
          )}

          {/* Transits */}
          {chartData.transits && chartData.transits.length > 0 && (
            <>
              <p
                className="mt-3 font-body text-[10px] font-medium uppercase tracking-[0.15em]"
                style={{ color: 'var(--color-text-muted)' }}
              >
                Today's Transits
              </p>
              <div className="space-y-1.5">
                {chartData.transits.map((t, i) => (
                  <p
                    key={i}
                    className="font-body text-xs"
                    style={{ color: 'var(--color-text-secondary)' }}
                  >
                    <span style={{ color: 'var(--color-gold-dim)' }}>{t.planet}</span>
                    {' '}{t.aspect}{' '}
                    <span style={{ color: 'var(--color-lavender-dim)' }}>{t.natal_planet}</span>
                  </p>
                ))}
              </div>
            </>
          )}
          {chartData.ascendant_available === false && (
            <div
              className="mt-3 p-3 rounded-lg glass-card"
              style={{
                borderLeft: '2px solid var(--color-gold)',
                background: 'rgba(201,168,76,0.05)',
              }}
            >
              <p
                className="font-body italic text-[11px] leading-relaxed"
                style={{
                  color: 'var(--color-lavender)',
                }}
              >
                Birth time not provided. Ascendant and house placements require an exact birth time — your planetary positions are shown below.
              </p>
            </div>
          )}
        </>
      ) : (
        <div 
          className="flex flex-col items-center justify-center h-full text-center p-4 rounded-xl border border-dashed"
          style={{ 
            borderColor: 'var(--color-border)', 
            background: 'rgba(10,6,24,0.3)' 
          }}
        >
          <span style={{ color: 'var(--color-gold-dim)', fontSize: '24px', marginBottom: '8px' }}>✧</span>
          <p className="font-body text-xs" style={{ color: 'var(--color-text-muted)' }}>
            Your chart will appear here once computed…
          </p>
        </div>
      )}
    </aside>
  );
}
