import React, { useState } from 'react';
import { useAppStore } from '../store';
import { useChat } from '../hooks/useChat';

interface FieldError {
  date?: string;
  place?: string;
}

export function BirthDetailsForm() {
  const setAppPhase = useAppStore((s) => s.setAppPhase);
  const setBirthDetails = useAppStore((s) => s.setBirthDetails);
  const isStreaming = useAppStore((s) => s.isStreaming);
  const { sendMessage } = useChat();

  const [name, setName] = useState('');
  const [date, setDate] = useState('');
  const [time, setTime] = useState('');
  const [place, setPlace] = useState('');
  const [errors, setErrors] = useState<FieldError>({});
  const [submitting, setSubmitting] = useState(false);

  const validate = (): boolean => {
    const e: FieldError = {};
    if (!date) e.date = 'Date of birth is required';
    else {
      const d = new Date(date);
      if (d > new Date()) e.date = 'Date cannot be in the future';
    }
    if (!place.trim()) e.place = 'Birth place is required';
    setErrors(e);
    return Object.keys(e).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!validate()) return;

    setSubmitting(true);
    setBirthDetails({ name: name.trim(), date, time: time || null, place: place.trim() });

    let msg = `Can you cast my chart? I was born on ${date} in ${place}.`;
    if (time) {
      msg = `Can you cast my chart? I was born on ${date} at ${time} in ${place}.`;
    } else {
      msg += ` I do not know my exact birth time.`;
    }

    setAppPhase('chat');
    await sendMessage(msg);
  };

  return (
    <div className="flex items-center justify-center min-h-screen px-4">
      <form
        onSubmit={handleSubmit}
        className="glass-card w-full max-w-[480px] p-8 sm:p-10 animate-fade-up"
      >
        {/* Header */}
        <div className="text-center mb-8">
          <h2
            className="font-heading text-3xl font-light tracking-wide"
            style={{ color: 'var(--color-gold)' }}
          >
            Enter Your Birth Details
          </h2>
          <p
            className="mt-2 font-body text-sm"
            style={{ color: 'var(--color-lavender)' }}
          >
            We'll compute your natal chart from the cosmos
          </p>
        </div>

        {/* Fields */}
        <div className="space-y-6">
          {/* Name */}
          <div>
            <label
              className="block font-body text-xs font-medium uppercase tracking-widest mb-2"
              style={{ color: 'var(--color-text-secondary)' }}
            >
              Full Name <span style={{ color: 'var(--color-text-muted)' }}>(optional)</span>
            </label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Your name"
              className="input-gold"
            />
          </div>

          {/* Date of Birth */}
          <div>
            <label
              className="block font-body text-xs font-medium uppercase tracking-widest mb-2"
              style={{ color: 'var(--color-text-secondary)' }}
            >
              Date of Birth
            </label>
            <input
              type="date"
              value={date}
              max={new Date().toISOString().split('T')[0]}
              onChange={(e) => { setDate(e.target.value); setErrors((p) => ({ ...p, date: undefined })); }}
              className="input-gold"
            />
            {errors.date && (
              <p className="mt-1 text-xs font-body" style={{ color: '#d4738a' }}>{errors.date}</p>
            )}
          </div>

          {/* Time of Birth */}
          <div>
            <label
              className="block font-body text-xs font-medium uppercase tracking-widest mb-2"
              style={{ color: 'var(--color-text-secondary)' }}
            >
              Time of Birth
              <span className="ml-2 normal-case tracking-normal" style={{ color: 'var(--color-text-muted)' }}>
                — improves accuracy
              </span>
            </label>
            <input
              type="time"
              value={time}
              onChange={(e) => setTime(e.target.value)}
              className="input-gold"
            />
          </div>

          {/* Place of Birth */}
          <div>
            <label
              className="block font-body text-xs font-medium uppercase tracking-widest mb-2"
              style={{ color: 'var(--color-text-secondary)' }}
            >
              Place of Birth
            </label>
            <input
              type="text"
              value={place}
              onChange={(e) => { setPlace(e.target.value); setErrors((p) => ({ ...p, place: undefined })); }}
              placeholder="City and country, e.g. Mumbai, India"
              className="input-gold"
            />
            {errors.place && (
              <p className="mt-1 text-xs font-body" style={{ color: '#d4738a' }}>{errors.place}</p>
            )}
          </div>
        </div>

        {/* Submit */}
        <button
          type="submit"
          disabled={submitting || isStreaming}
          className="w-full mt-8 py-3.5 rounded-input font-body font-medium text-sm tracking-wide
                     text-void transition-all duration-300
                     disabled:opacity-40 disabled:cursor-not-allowed"
          style={{
            background: 'linear-gradient(135deg, #c9a84c 0%, #8a6f30 100%)',
            boxShadow: '0 0 24px rgba(201,168,76,0.2)',
          }}
        >
          {submitting ? (
            <span className="flex items-center justify-center gap-2">
              <span className="inline-block w-4 h-4 border-2 border-void/30 border-t-void rounded-full animate-spin" />
              Casting…
            </span>
          ) : (
            'Cast My Chart →'
          )}
        </button>
      </form>
    </div>
  );
}
