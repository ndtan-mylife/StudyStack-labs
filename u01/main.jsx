import { createRoot } from 'react-dom/client';
const { default: App } = __SRC__ === 'solution' ? await import('./solution/App.tsx') : await import('./src/App.tsx');
createRoot(document.getElementById('root')).render(<App />);
