import { useEffect, useState } from 'react';
import { NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom';
import { api } from '../api/client';
import { useAuth } from '../context/AuthContext';
import Icon from './Icon';
import Logo from './Logo';

const NAV = [
  ['/dashboard', 'Dashboard', 'dashboard'], ['/scan/url', 'URL Scanner', 'link'], ['/scan/email', 'Email Analyzer', 'mail'], ['/scan/sms', 'SMS Scam Detector', 'message'],
  ['/history', 'Scan History', 'history'], ['/reports', 'Threat Reports', 'chart'], ['/awareness', 'Awareness Center', 'book'], ['/about', 'About Project', 'info'],
];

export default function Layout() {
  const { user, logout } = useAuth();
  const nav = useNavigate();
  const loc = useLocation();
  const [open, setOpen] = useState(false);
  const [model, setModel] = useState(null);
  useEffect(() => { setOpen(false); window.scrollTo(0, 0); }, [loc.pathname]);
  useEffect(() => { api.modelInfo().then(setModel).catch(() => {}); }, []);

  const link = ([to, label, icon]) => (
    <NavLink key={to} to={to} className={({ isActive }) => `group flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm transition ${isActive ? 'bg-gradient-to-r from-cyan-400/15 to-blue-500/10 text-cyan-200 shadow-[inset_2px_0_0_#22d3ee]' : 'text-slate-400 hover:bg-white/[0.05] hover:text-white'}`}>
      <Icon name={icon} className="h-[18px] w-[18px]" />{label}
    </NavLink>
  );

  return (
    <div className="min-h-screen lg:pl-64">
      {open && <div className="fixed inset-0 z-30 bg-black/60 lg:hidden" onClick={() => setOpen(false)} />}
      <aside className={`fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-white/[0.06] bg-navy-900 px-3 py-5 transition-transform duration-300 lg:translate-x-0 ${open ? 'translate-x-0' : '-translate-x-full'}`} aria-label="Main navigation">
        <div className="mb-6 px-2"><Logo /></div>
        <nav className="flex-1 space-y-1 overflow-y-auto">
          {NAV.map(link)}
          {user?.role === 'admin' && <div className="pt-3"><div className="px-3 pb-1 text-[10px] uppercase tracking-widest text-slate-600">Administration</div>{link(['/admin', 'Admin Dashboard', 'admin'])}</div>}
        </nav>
        <div className="mt-4 rounded-xl border border-white/[0.07] bg-white/[0.03] p-3">
          <div className="truncate text-sm font-medium text-white">{user?.name}</div>
          <div className="truncate text-xs text-slate-500">{user?.email}</div>
          <div className="mt-2 flex items-center justify-between"><span className="chip !py-0.5 capitalize">{user?.is_demo ? 'demo account' : user?.role}</span>
            <button className="flex items-center gap-1.5 text-xs text-slate-400 hover:text-red-300" onClick={() => { logout(); nav('/'); }}><Icon name="logout" className="h-4 w-4" />Sign out</button></div>
        </div>
      </aside>

      <header className="sticky top-0 z-20 flex items-center justify-between border-b border-white/[0.06] bg-navy-950/85 px-4 py-3 backdrop-blur lg:hidden">
        <Logo size={28} />
        <button className="btn-ghost !p-2" onClick={() => setOpen(true)} aria-label="Open menu"><Icon name="menu" /></button>
      </header>
      {model?.demo_mode && (
        <div className="border-b border-amber-400/20 bg-amber-400/10 px-4 py-2 text-center text-xs text-amber-200">
          <b>DEMO MODE</b> - models are trained on synthetic data for demonstration. Predictions are illustrative, not production-grade.
        </div>
      )}
      <main className="mx-auto max-w-6xl px-4 py-6 sm:px-6 lg:py-8"><Outlet /></main>
    </div>
  );
}
