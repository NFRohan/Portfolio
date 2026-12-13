import { resolve } from 'path';
import { defineConfig } from 'vite';

export default defineConfig({
    build: {
        rollupOptions: {
            input: {
                main: resolve(__dirname, 'index.html'),
                shelfwatch: resolve(__dirname, 'shelfwatch.html'),
                pixtools: resolve(__dirname, 'pixtools.html'),
                statusmonitor: resolve(__dirname, 'statusmonitor.html'),
                crawlerrag: resolve(__dirname, 'crawler-rag.html'),
                routinemaker: resolve(__dirname, 'routine-maker.html'),
                interviewprepper: resolve(__dirname, 'interview-prepper.html'),
                neoalarm: resolve(__dirname, 'neoalarm.html'),
                retailos: resolve(__dirname, 'retailos-lite.html'),
                deskemy: resolve(__dirname, 'deskemy.html'),
                deliverylens: resolve(__dirname, 'deliverylens.html'),
                homelab: resolve(__dirname, 'homelab.html'),
                platformsecurity: resolve(__dirname, 'platform-security.html'),
                // Vercel serves dist/404.html for any unmatched route.
                notfound: resolve(__dirname, '404.html'),
            },
        },
    },
});
