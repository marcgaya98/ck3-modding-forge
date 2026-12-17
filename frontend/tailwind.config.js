/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        paradox: {
          obsidian: '#0b0d11',
          panel: '#12161f',
          elevated: '#181e2a',
          border: '#2b2822',
          gold: '#c8a45d',
          goldBright: '#e3c47f',
          goldMuted: '#8a6f3b',
          crimson: '#9e2a2b',
          parchment: '#e5dfd3',
          muted: '#9299a8',
        },
      },
      fontFamily: {
        display: ['"Cinzel"', 'Georgia', 'serif'],
        sans: ['"Inter"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'SFMono-Regular', 'monospace'],
      },
      boxShadow: {
        paradox: '0 10px 30px -10px rgba(0, 0, 0, 0.75), inset 0 1px 0 0 rgba(200, 164, 93, 0.14)',
      },
    },
  },
  plugins: [],
};
