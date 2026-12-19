import { useEffect, useState } from 'react';
import { NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import Icon from './Icon';
import Logo from './Logo';

const NAV = [
  ['/dashboard', 'Dashboard'], ['/scan/url', 'Check a link'], ['/scan/email', 'Check an email'], ['/scan/sms', 'Check an SMS'],
  ['/history', 'History'], ['/reports', 'Reports'], ['/awareness', 'Learn'],
];

export default function Layout() {
  const { user, logout } = useAuth();
  const nav = useNavigate();
  const loc = useLocation();
  const [open, setOpen] = useState(false);
  useEffect(() => { setOpen(false); window.scrollTo(0, 0); }, [loc.pathname]);

  const items = user?.role === 'admin' ? [...NAV, ['/admin', 'Admin']] : NAV;
  const link = ([to, label], mobile) => (
    <NavLink key={to} to={to} className={({ isActive }) => `${mobile ? 'block px-3 py-2.5 text-base' : 'px-3 py-2 text-sm'} rounded-lg font-medium transition ${isActive ? 'bg-ink text-white' : 'text-slate-300 hover:bg-ink/[0.07] hover:text-ink'}`}>{label}</NavLink>
  );

  return (
    <div className="min-h-screen">
      <header className="sticky top-0 z-30 border-b border-ink/[0.12] bg-navy-950/95 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center gap-4 px-4 py-3 sm:px-6">
          <NavLink to="/dashboard" aria-label="CyberShield home"><Logo size={28} /></NavLink>
          <nav className="ml-4 hidden flex-1 items-center gap-1 lg:flex" aria-label="Main navigation">{items.map((i) => link(i))}</nav>
          <div className="ml-auto hidden items-center gap-3 lg:flex">
            <div className="text-right leading-tight"><div className="max-w-[10rem] truncate text-sm font-semibold text-ink">{user?.name}</div><div className="text-xs text-slate-500">{user?.is_demo ? 'Demo account' : user?.role}</div></div>
            <button className="btn-ghost !px-3 !py-2" onClick={() => { logout(); nav('/'); }}><Icon name="logout" className="h-4 w-4" />Sign out</button>
          </div>
          <button className="btn-ghost ml-auto !p-2 lg:hidden" onClick={() => setOpen((o) => !o)} aria-label="Toggle menu" aria-expanded={open}><Icon name={open ? 'x' : 'menu'} /></button>
        </div>
        {open && (
          <div className="border-t border-ink/[0.12] bg-white px-4 py-3 lg:hidden">
            <nav className="space-y-1" aria-label="Mobile navigation">{items.map((i) => link(i, true))}</nav>
            <div className="mt-3 flex items-center justify-between border-t border-ink/[0.1] pt-3"><div className="text-sm text-ink">{user?.name}</div>
              <button className="btn-ghost !py-1.5" onClick={() => { logout(); nav('/'); }}>Sign out</button></div>
          </div>
        )}
      </header>
      <main className="mx-auto max-w-6xl px-4 py-6 sm:px-6 lg:py-8"><Outlet /></main>
    </div>
  );
}
