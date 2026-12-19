/** @type {import('tailwindcss').Config} */
// Light "evidence desk" theme. The old dark-theme utility names are kept but remapped,
// so every page picks up the new palette: navy = paper tones, slate = ink greys, cyan = brand indigo.
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        ink: '#0f1720',
        navy: { 950: '#eceff3', 900: '#ffffff', 850: '#ffffff', 800: '#f5f7f9', 700: '#dfe4ea', 600: '#c5cdd8' },
        slate: { 100: '#18212b', 200: '#233040', 300: '#33414f', 400: '#4f5c6a', 500: '#68758a', 600: '#8a95a5' },
        cyan: { 200: '#262b86', 300: '#2f35a4', 400: '#4348d6', 500: '#3a3fbf' },
        blue: { 300: '#2b4fc2', 500: '#2f35a4' },
        emerald: { 200: '#0c5530', 300: '#12703f', 400: '#1b9558' },
        red: { 200: '#86190f', 300: '#ad241a', 400: '#d33f33', 500: '#c4302a' },
        amber: { 200: '#6e4200', 300: '#8f5800', 400: '#c78200' },
        orange: { 200: '#7e3700' },
      },
      fontFamily: {
        display: ['"Bricolage Grotesque"', 'system-ui', 'sans-serif'],
        sans: ['"Public Sans"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'monospace'],
      },
      keyframes: { fadeUp: { '0%': { opacity: 0, transform: 'translateY(8px)' }, '100%': { opacity: 1, transform: 'none' } } },
      animation: { fadeUp: 'fadeUp .35s ease both' },
    },
  },
  plugins: [],
};
