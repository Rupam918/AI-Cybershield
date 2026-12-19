/** @type {import('tailwindcss').Config} */
// "Night operations" theme. Semantic names are kept so every page inherits it:
//   ink = light text/overlay colour, navy = void-to-panel surfaces, slate = muted text, cyan = electric blue.
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        ink: '#e8efff',
        navy: { 950: '#03060e', 900: '#070e1f', 850: '#0a1530', 800: '#0e1c3d', 700: '#16294f', 600: '#233c6e' },
        slate: { 100: '#f1f5ff', 200: '#dbe4fa', 300: '#b8c5e3', 400: '#8d9cc0', 500: '#6a7a9f', 600: '#4b5a7e' },
        cyan: { 200: '#b6ccff', 300: '#86a9ff', 400: '#4d86ff', 500: '#2f66f5' },
        blue: { 300: '#86a9ff', 500: '#2f66f5' },
        emerald: { 200: '#a7f3d0', 300: '#6ee7b7', 400: '#34d399' },
        red: { 200: '#fecaca', 300: '#fca5a5', 400: '#f87171', 500: '#ef4444' },
        amber: { 200: '#fde68a', 300: '#fcd34d', 400: '#fbbf24' },
        orange: { 200: '#fed7aa' },
      },
      fontFamily: {
        display: ['Syne', 'system-ui', 'sans-serif'],
        sans: ['Manrope', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'monospace'],
      },
      keyframes: {
        marquee: { '0%': { transform: 'translateX(0)' }, '100%': { transform: 'translateX(-50%)' } },
        gridmove: { '0%': { backgroundPosition: '0 0' }, '100%': { backgroundPosition: '0 56px' } },
        pulseDot: { '0%,100%': { opacity: 1, transform: 'scale(1)' }, '50%': { opacity: 0.4, transform: 'scale(1.6)' } },
        fadeUp: { '0%': { opacity: 0, transform: 'translateY(10px)' }, '100%': { opacity: 1, transform: 'none' } },
      },
      animation: { marquee: 'marquee 40s linear infinite', gridmove: 'gridmove 2.4s linear infinite', pulseDot: 'pulseDot 2s ease-in-out infinite', fadeUp: 'fadeUp .4s ease both' },
    },
  },
  plugins: [],
};
