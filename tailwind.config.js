/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        navy: {
          950: '#07101E',
          900: '#0B172A',
          800: '#132238',
          700: '#1E3352',
        },
        gold: {
          100: '#FAF1D6',
          200: '#F2DE9E',
          300: '#EBD07A',
          400: '#DDB653',
          500: '#C89B3C',
          600: '#A67C28',
        },
        ivory: {
          50: '#FDFBF7',
          100: '#F9F5EE',
          200: '#F2EBD9',
        },
        bronze: '#A66334',
      },
      fontFamily: {
        display: ['"Cinzel"', 'Georgia', 'serif'],
        tagline: ['"Cormorant Garamond"', 'Georgia', 'serif'],
        sans: ['"Plus Jakarta Sans"', 'system-ui', 'sans-serif'],
      },
      backgroundImage: {
        'gold-gradient': 'linear-gradient(135deg, #F3DA8D 0%, #DBB14F 48%, #C49132 100%)',
        'gold-gradient-hover': 'linear-gradient(135deg, #F8E4A3 0%, #E4BC5D 48%, #CF9C3D 100%)',
        'navy-gradient': 'linear-gradient(180deg, #07101E 0%, #0B172A 60%, #132238 100%)',
      },
      boxShadow: {
        'gold-sm': '0 4px 18px rgba(200, 155, 60, 0.25)',
        'gold-md': '0 10px 28px rgba(200, 155, 60, 0.30)',
        'navy-lg': '0 24px 60px rgba(7, 16, 30, 0.24)',
        'card': '0 12px 35px rgba(11, 23, 42, 0.08)',
      },
    },
  },
  plugins: [],
};
