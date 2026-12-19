import { Suspense, lazy } from 'react';
import { Route, Routes, useLocation } from 'react-router-dom';
import CursorLight from './components/CursorLight';
import Layout from './components/Layout';
import RequireAuth from './components/RequireAuth';
import ScannerPage from './components/ScannerPage';
import Admin from './pages/Admin';
import Auth from './pages/Auth';
import Awareness from './pages/Awareness';
import Dashboard from './pages/Dashboard';
import History from './pages/History';
import Landing from './pages/Landing';
import Reports from './pages/Reports';

const NetworkBackground = lazy(() => import('./components/NetworkBackground'));

export default function App() {
  const loc = useLocation();
  return (
    <>
      <Suspense fallback={null}><NetworkBackground opacity={loc.pathname === '/' ? 0.85 : 0.5} /></Suspense>
      <CursorLight />
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<Auth mode="login" />} />
      <Route path="/register" element={<Auth mode="register" />} />
      <Route element={<RequireAuth />}>
        <Route element={<Layout />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/scan/url" element={<ScannerPage kind="url" />} />
          <Route path="/scan/email" element={<ScannerPage kind="email" />} />
          <Route path="/scan/sms" element={<ScannerPage kind="sms" />} />
          <Route path="/history" element={<History />} />
          <Route path="/reports" element={<Reports />} />
          <Route path="/awareness" element={<Awareness />} />
          <Route element={<RequireAuth admin />}><Route path="/admin" element={<Admin />} /></Route>
        </Route>
      </Route>
      <Route path="*" element={<div className="relative z-10 grid min-h-screen place-items-center text-slate-400">Page not found. <a className="ml-2 text-cyan-300" href="/">Back to home</a></div>} />
    </Routes>
    </>
  );
}
