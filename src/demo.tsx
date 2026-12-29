import React from 'react';
import { createRoot } from 'react-dom/client';
import { AugmentationLab } from './components/AugmentationLab';
import './index.css';

createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <main className="mx-auto max-w-7xl space-y-6 px-3 py-6 sm:p-8">
      <header className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="font-mono text-sm font-bold tracking-wide text-cyan-300">NEUROCLASS / SYNTHETIC MRI LAB</p>
          <p className="mt-2 max-w-2xl text-sm text-slate-300">
            Explore how preprocessing changes synthetic images and their pixel distributions.
            This educational demo uses generated examples only and provides no medical predictions.
          </p>
        </div>
        <a href="https://github.com/Ishank2301/NeuroClass" className="text-sm text-cyan-300 underline">View source</a>
      </header>
      <AugmentationLab />
    </main>
  </React.StrictMode>
);
