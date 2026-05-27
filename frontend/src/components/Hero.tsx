import { ZodiacWheel } from './ZodiacWheel';
import { useAppStore } from '../store';

export function Hero() {
  const setAppPhase = useAppStore((s) => s.setAppPhase);

  return (
    <section
      id="hero"
      className="relative flex flex-col items-center justify-center min-h-screen px-6 overflow-hidden"
    >
      {/* Zodiac wheel behind text */}
      <ZodiacWheel />

      {/* Content */}
      <div className="relative z-10 flex flex-col items-center text-center max-w-xl animate-fade-up">
        {/* Headline */}
        <h1
          className="font-heading text-6xl sm:text-7xl md:text-[72px] font-light tracking-wide leading-tight"
          style={{
            color: 'var(--color-gold)',
            textShadow: '0 0 40px rgba(201,168,76,0.25), 0 0 80px rgba(201,168,76,0.1)',
          }}
        >
          Your Personal Astrologer
        </h1>

        {/* Subheadline */}
        <p
          className="mt-6 text-lg font-body max-w-[480px] leading-relaxed"
          style={{ color: 'var(--color-lavender)' }}
        >
          Discover the cosmic blueprint written in the stars at the moment of
          your birth.
        </p>

        {/* CTA Buttons */}
        <div className="mt-10 flex flex-col sm:flex-row items-center gap-4">
          <button
            id="cta-begin"
            onClick={() => setAppPhase('form')}
            className="px-8 py-3 rounded-input font-body font-medium text-sm tracking-wide
                       border border-gold text-gold bg-transparent
                       hover:bg-gold hover:text-void
                       transition-all duration-300 ease-out
                       shadow-[0_0_20px_rgba(201,168,76,0.1)]
                       hover:shadow-[0_0_30px_rgba(201,168,76,0.25)]"
          >
            Begin Your Reading
          </button>

          <a
            href="#how-it-works"
            id="cta-how"
            className="px-8 py-3 rounded-input font-body font-medium text-sm tracking-wide
                       border border-lavender-dim text-lavender bg-transparent
                       hover:border-lavender hover:text-text-primary
                       transition-all duration-300 ease-out"
          >
            How It Works
          </a>
        </div>
      </div>
    </section>
  );
}
