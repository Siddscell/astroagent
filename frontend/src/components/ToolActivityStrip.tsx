import { useEffect, useState } from 'react';

interface Props {
  status: string | null;
  isStreaming: boolean;
}

const STEPS = [
  { id: 'geocode', label: 'Resolving birthplace', match: ['resolve', 'geocode', 'birthplace'] },
  { id: 'chart', label: 'Computing natal chart', match: ['compute', 'chart'] },
  { id: 'transit', label: 'Checking transits', match: ['transit', 'daily'] },
  { id: 'generate', label: 'Generating interpretation', match: [] }, // Fallback when streaming but no tool
];

export function ToolActivityStrip({ status, isStreaming }: Props) {
  const [activeStep, setActiveStep] = useState<number>(-1);
  const [completed, setCompleted] = useState<boolean>(false);
  const [visible, setVisible] = useState<boolean>(false);

  useEffect(() => {
    if (isStreaming) {
      setVisible(true);
      setCompleted(false);

      if (status) {
        const lowerStatus = status.toLowerCase();
        const stepIndex = STEPS.findIndex(s => s.match.some(m => lowerStatus.includes(m)));
        if (stepIndex !== -1) {
          setActiveStep(Math.max(activeStep, stepIndex));
        }
      } else {
        // If streaming but no tool status, we are generating
        setActiveStep(3); 
      }
    } else {
      // Stream finished
      if (activeStep >= 0) {
        setActiveStep(4); // All done
        setCompleted(true);
        const timer = setTimeout(() => setVisible(false), 2000);
        return () => clearTimeout(timer);
      } else {
        setVisible(false);
      }
    }
  }, [status, isStreaming]);

  if (!visible && !isStreaming) return null;

  // If no steps started yet but we are visible (e.g. just started thinking)
  const currentStep = activeStep < 0 ? 0 : activeStep;

  return (
    <div className="flex w-full justify-start my-4 ml-12">
      <div
        className="flex flex-col gap-2 px-5 py-3 rounded-xl font-body text-[13px] font-medium"
        style={{
          background: 'rgba(17,13,36,0.6)',
          border: '1px solid var(--color-border)',
        }}
      >
        {STEPS.map((step, idx) => {
          const isCompleted = currentStep > idx || completed;
          const isActive = currentStep === idx && !completed;
          const isPending = currentStep < idx && !completed;

          if (isPending && idx > currentStep + 1) return null; // Only show up to next step

          return (
            <div
              key={step.id}
              className={`flex items-center gap-3 transition-opacity duration-300 ${
                isPending ? 'opacity-40' : 'opacity-100'
              }`}
              style={{
                color: isCompleted ? 'var(--color-text-secondary)' : isActive ? 'var(--color-gold)' : 'var(--color-text-muted)',
              }}
            >
              <div className="w-4 flex justify-center">
                {isCompleted ? (
                  <span style={{ color: 'var(--color-gold)' }}>✓</span>
                ) : isActive ? (
                  <span className="w-1.5 h-1.5 rounded-full bg-current animate-pulse" />
                ) : (
                  <span className="w-1 h-1 rounded-full bg-current opacity-50" />
                )}
              </div>
              <span className={isActive ? 'animate-pulse' : ''}>
                {step.label}
                {isActive && <span className="animated-ellipsis" />}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
