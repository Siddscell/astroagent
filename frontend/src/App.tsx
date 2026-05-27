import { useAppStore } from './store';
import { Hero } from './components/Hero';
import { HowItWorks } from './components/HowItWorks';
import { BirthDetailsForm } from './components/BirthDetailsForm';
import { ChatWindow } from './components/ChatWindow';

function App() {
  const appPhase = useAppStore((s) => s.appPhase);

  return (
    <div className="relative min-h-screen overflow-x-hidden" style={{ background: 'var(--color-void)' }}>
      {/* Star field */}
      <div className="star-field" />

      {/* Content */}
      <div className="relative z-10">
        {appPhase === 'landing' && (
          <div className="phase-active">
            <Hero />
            <HowItWorks />

            {/* Footer */}
            <footer
              className="text-center py-5 font-body text-xs"
              style={{ color: 'var(--color-text-muted)' }}
            >
              ✦ Aradhana · AI Astrology Companion · For guidance and reflection only
            </footer>
          </div>
        )}

        {appPhase === 'form' && (
          <div className="phase-active">
            <BirthDetailsForm />
          </div>
        )}

        {appPhase === 'chat' && (
          <div className="phase-active">
            <ChatWindow />
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
