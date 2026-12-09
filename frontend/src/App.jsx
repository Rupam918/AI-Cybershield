import { Route, Routes } from 'react-router-dom';
import Layout from './components/Layout';
import RequireAuth from './components/RequireAuth';
import ScannerPage from './components/ScannerPage';
import About from './pages/About';
import Admin from './pages/Admin';
import Auth from './pages/Auth';
import Awareness from './pages/Awareness';
import Dashboard from './pages/Dashboard';
import History from './pages/History';
import Landing from './pages/Landing';
import Reports from './pages/Reports';

export default function App() {
  return (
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
          <Route path="/about" element={<About />} />
          <Route element={<RequireAuth admin />}><Route path="/admin" element={<Admin />} /></Route>
        </Route>
      </Route>
      <Route path="*" element={<div className="grid min-h-screen place-items-center text-slate-400">Page not found. <a className="ml-2 text-cyan-300" href="/">Home</a></div>} />
    </Routes>
  );
}
