// Nové rozhraní zpěvníku (React). Sestaví se do jednoho souboru ../novy/index.html, který běží na GitHub Pages i offline.
import {defineConfig} from 'vite';import react from '@vitejs/plugin-react';import tailwind from '@tailwindcss/vite';import {viteSingleFile} from 'vite-plugin-singlefile';
export default defineConfig({base:'./',plugins:[react(),tailwind(),viteSingleFile()],build:{outDir:'../novy',emptyOutDir:true}});
