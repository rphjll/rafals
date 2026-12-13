import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [vue(), tailwindcss()],
  server: {
    // Sous Windows, Docker ne voit pas toujours les fichiers modifiés : on les surveille en boucle.
    // Toutes les 2,5 s (10 fois par seconde par défaut) : sous Windows, lire un fichier du dossier partagé prend
    // jusqu'à 60 ms ; revérifier les 226 fichiers chaque seconde bouchait la file des lectures et la page mettait
    // 5 à 50 s à s'ouvrir (mesuré le 08/12/2026). Images toutes les 10 s, dossier dist (ancien build) ignoré.
    watch: { usePolling: true, interval: 2500, binaryInterval: 10000, ignored: ['**/dist/**'] },
    // Prépare TOUS les écrans dès le démarrage de Vite, pas seulement l'accueil : les pages sont chargées à la
    // demande, donc sans ça Vite ne les préparait qu'au premier clic (1,5 à 3 s par fichier avec Docker limité
    // à 1 cœur, soit 5 s et plus de bouton « mort » ; mesuré le 09/12/2026). Une fois prêts, 0,03 à 0,06 s.
    warmup: { clientFiles: ['./src/main.ts', './src/**/*.vue', './src/**/*.ts'] },
    // Les adresses /api partent vers la boîte « backend »
    proxy: { '/api': 'http://backend:8000' },
  },
})
