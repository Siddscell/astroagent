const steps = [
  {
    number: '1',
    title: 'Share your birth details',
    desc: 'Date, time, and place of birth',
  },
  {
    number: '2',
    title: 'Your chart is computed',
    desc: 'Planetary positions calculated in seconds',
  },
  {
    number: '3',
    title: 'Ask anything',
    desc: 'Get personalised cosmic guidance',
  },
];

export function HowItWorks() {
  return (
    <section
      id="how-it-works"
      className="relative z-10 px-6 pb-24 pt-12 max-w-3xl mx-auto"
    >
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-8">
        {steps.map((step) => (
          <div key={step.number} className="flex flex-col items-center text-center gap-3">
            {/* Number badge */}
            <span
              className="inline-flex items-center justify-center w-10 h-10 rounded-full
                         border font-body text-sm font-semibold"
              style={{
                borderColor: 'var(--color-gold)',
                color: 'var(--color-gold)',
              }}
            >
              {step.number}
            </span>

            <h3
              className="font-body text-sm font-medium"
              style={{ color: 'var(--color-text-primary)' }}
            >
              {step.title}
            </h3>

            <p
              className="font-body text-xs leading-relaxed"
              style={{ color: 'var(--color-text-muted)' }}
            >
              {step.desc}
            </p>
          </div>
        ))}
      </div>
    </section>
  );
}
