/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        void: '#05030f',
        deep: '#0a0618',
        surface: '#110d24',
        border: '#1e1535',
        'border-glow': '#2d1f55',
        gold: '#c9a84c',
        'gold-dim': '#8a6f30',
        lavender: '#9b8ec4',
        'lavender-dim': '#5c5280',
        'text-primary': '#f0ede6',
        'text-secondary': '#9b8ec4',
        'text-muted': '#4a4268',
        'user-bubble': '#1a1040',
        'ai-bubble': '#0d0920',
      },
      fontFamily: {
        heading: ['"Cormorant Garamond"', 'serif'],
        body: ['Inter', 'sans-serif'],
      },
      borderRadius: {
        card: '12px',
        input: '8px',
        bubble: '20px',
      },
      animation: {
        'zodiac-spin': 'spin 60s linear infinite',
        'fade-up': 'fadeUp 600ms ease forwards',
        'fade-in': 'fadeIn 400ms ease forwards',
        'pulse-glow': 'pulseGlow 2s ease-in-out infinite',
      },
      keyframes: {
        fadeUp: {
          '0%': { opacity: '0', transform: 'translateY(20px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        pulseGlow: {
          '0%, 100%': { opacity: '0.6' },
          '50%': { opacity: '1' },
        },
      },
    },
  },
  plugins: [],
}
