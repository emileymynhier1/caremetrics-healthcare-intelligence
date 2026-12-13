import React,{lazy,Suspense} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';
const App=import.meta.env.VITE_PUBLIC_DEMO==='true'?lazy(()=>import('./public/PublicApp')):lazy(()=>import('./App'));
createRoot(document.getElementById('root')!).render(<React.StrictMode><Suspense fallback={<p style={{padding:32}}>Loading CareMetrics…</p>}><App/></Suspense></React.StrictMode>);
