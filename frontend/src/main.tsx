import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import './index.css';
import { RestModdingGateway } from './infrastructure/restModdingGateway';
import { AppShell } from './presentation/AppShell';

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL ?? '';
const moddingGateway = new RestModdingGateway(apiBaseUrl);

const rootElement = document.getElementById('root');
if (!rootElement) {
  throw new Error('Failed to locate #root mount element in index.html.');
}

createRoot(rootElement).render(
  <StrictMode>
    <AppShell gateway={moddingGateway} />
  </StrictMode>,
);
