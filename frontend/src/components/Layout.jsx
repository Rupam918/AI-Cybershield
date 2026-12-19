import { useEffect, useState } from 'react';
import { NavLink, useLocation, useNavigate, useOutlet } from 'react-router-dom';
import { AnimatePresence, motion } from 'framer-motion';
import { useAuth } from '../context/AuthContext';
import Footer from './Footer';
import Icon from './Icon';
import Logo from './Logo';
import PageTransition from './PageTransition';

const NAV = [
  ['/dashboard', 'Dashboard'], ['/scan/url', 'Link'], ['/scan/email', 'Email'], ['/scan/sms', 'SMS'],
  ['/history', 'History'], ['/reports', 'Reports'], ['/awareness', 'Learn'],
];

export default function Layout() {
  const { user, logout } = useAuth();
  const nav = useNavigate();
  const loc = useLocation();
  const outlet = useOutlet();
  const [open, setOpen] = useState(false);
  useEffect(() => { setOpen(false); window.scrollTo(0, 0); }, [loc.pathname]);

  const items = user?.role === 'admin' ? [...NAV, ['/admin', 'Admin']] : NAV;
  const active = (to) => loc.pathname === to;

  return (
    <div className="relative z-10 flex min-h-screen flex-col">
      <header className="fixed inset-x-0 top-3 z-40 px-3 sm:px-5">
        <div className="mx-auto flex max-w-6xl items-center gap-3 rounded-2xl border border-ink/[0.1] bg-navy-900/60 px-3 py-2 shadow-[0_20px_50px_-20px_rgba(0,0,0,.9),inset_0_1px_0_rgba(255,255,255,.06)] backdrop-blur-xl sm:px-4">
          <NavLink to="/dashboard" aria-label="CyberShield home" className="shrink-0"><Logo size={28} /></NavLink>
          <nav className="ml-2 hidden flex-1 items-center gap-0.5 lg:flex" aria-label="Main navigation">
            {items.map(([to, label]) => (
              <NavLink key={to} to={to} className={`relative rounded-lg px-3 py-2 text-sm font-semibold transition-colors ${active(to) ? 'text-white' : 'text-slate-400 hover:text-ink'}`}>
                {active(to) && <motion.span layoutId="nav-pill" className="absolute inset-0 rounded-lg border border-cyan-300/30 bg-cyan-400/20 shadow-[0_0_24px_-4px_rgba(77,134,255,.8)]" transition={{ type: 'spring', stiffness: 420, damping: 34 }} />}
                <span className="relative">{label}</span>
              </NavLink>
            ))}
          </nav>
          <div className="ml-auto hidden items-center gap-3 lg:flex">
            <div className="text-right leading-tight"><div className="max-w-[9rem] truncate text-sm font-semibold text-ink">{user?.name}</div><div className="text-xs text-slate-500">{user?.is_demo ? 'Sample account' : user?.role}</div></div>
            <button className="btn-ghost !px-3 !py-2" onClick={() => { logout(); nav('/'); }}><Icon name="logout" className="h-4 w-4" />Sign out</button>
          </div>
          <button className="btn-ghost ml-auto !p-2 lg:hidden" onClick={() => setOpen((o) => !o)} aria-label="Toggle menu" aria-expanded={open}><Icon name={open ? 'x' : 'menu'} /></button>
        </div>
        <AnimatePresence>
          {open && (
            <motion.div initial={{ opacity: 0, y: -8, scale: 0.98 }} animate={{ opacity: 1, y: 0, scale: 1 }} exit={{ opacity: 0, y: -8, scale: 0.98 }} transition={{ duration: 0.2 }}
              className="mx-auto mt-2 max-w-6xl rounded-2xl border border-ink/[0.1] bg-navy-900/90 p-3 backdrop-blur-xl lg:hidden">
              <nav className="grid grid-cols-2 gap-1.5" aria-label="Mobile navigation">
                {items.map(([to, label]) => <NavLink key={to} to={to} className={`rounded-lg px-3 py-2.5 text-sm font-semibold ${active(to) ? 'bg-cyan-400/20 text-white' : 'text-slate-300 hover:bg-ink/[0.06]'}`}>{label}</NavLink>)}
              </nav>
              <div className="mt-3 flex items-center justify-between border-t border-ink/[0.08] pt-3"><div className="text-sm text-ink">{user?.name}</div>
                <button className="btn-ghost !py-1.5" onClick={() => { logout(); nav('/'); }}>Sign out</button></div>
            </motion.div>
          )}
        </AnimatePresence>
      </header>
      <main className="mx-auto w-full max-w-6xl flex-1 px-4 pb-6 pt-28 sm:px-6 lg:pt-32">
        <AnimatePresence mode="wait" initial={false}><PageTransition key={loc.pathname}>{outlet}</PageTransition></AnimatePresence>
      </main>
      <Footer />
    </div>
  );
}
