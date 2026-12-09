import { useState } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import { BookOpen, FileBarChart, Globe, History, Info, LayoutDashboard, LogOut, Mail, Menu, MessageSquareWarning, ShieldCheck, UserCog, X } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { Logo } from "./ui";

const NAV = [
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/scan/url", label: "URL Scanner", icon: Globe },
  { to: "/scan/email", label: "Email Analyzer", icon: Mail },
  { to: "/scan/sms", label: "SMS Scam Detector", icon: MessageSquareWarning },
  { to: "/history", label: "Scan History", icon: History },
  { to: "/reports", label: "Threat Reports", icon: FileBarChart },
  { to: "/awareness", label: "Awareness Center", icon: BookOpen },
  { to: "/about", label: "About Project", icon: Info },
];

function SideLink({ item, onClick }) {
  return (
    <NavLink to={item.to} onClick={onClick}
      className={({ isActive }) => `group flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all ${isActive ? "bg-cyan-400/10 text-cyan-200 shadow-[inset_2px_0_0_#22d3ee]" : "text-slate-400 hover:bg-white/[0.05] hover:text-slate-100"}`}>
      <item.icon size={18} className="shrink-0" /> {item.label}
    </NavLink>
  );
}

function PublicShell() {
  const { user } = useAuth();
  return (
    <div className="min-h-screen">
      <header className="sticky top-0 z-30 border-b border-white/[0.06] bg-ink-950/80 backdrop-blur-lg">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-3">
          <Link to="/"><Logo /></Link>
          <nav className="flex items-center gap-1 text-sm">
            <NavLink to="/awareness" className="hidden rounded-lg px-3 py-2 text-slate-400 hover:text-white sm:block">Awareness</NavLink>
            <NavLink to="/about" className="hidden rounded-lg px-3 py-2 text-slate-400 hover:text-white sm:block">About</NavLink>
            <Link to={user ? "/dashboard" : "/login"} className="btn-primary !py-2">{user ? "Open dashboard" : "Sign in"}</Link>
          </nav>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-8"><Outlet /></main>
    </div>
  );
}

export default function Shell() {
  const { user, logout } = useAuth();
  const [open, setOpen] = useState(false);
  const nav = useNavigate();
  if (!user) return <PublicShell />;
  const items = user.role === "admin" ? [...NAV, { to: "/admin", label: "Admin Dashboard", icon: UserCog }] : NAV;
  const bye = () => { logout(); nav("/"); };

  const sidebar = (
    <div className="flex h-full flex-col">
      <Link to="/" className="px-5 py-5" onClick={() => setOpen(false)}><Logo /></Link>
      <nav className="flex-1 space-y-1 overflow-y-auto px-3" aria-label="Main navigation">{items.map((it) => <SideLink key={it.to} item={it} onClick={() => setOpen(false)} />)}</nav>
      <div className="m-3 rounded-xl border border-white/[0.07] bg-white/[0.03] p-3">
        <div className="flex items-center gap-3">
          <span className="grid h-9 w-9 place-items-center rounded-full bg-gradient-to-br from-cyan-400 to-blue-500 font-display text-sm font-bold text-ink-950">{user.name[0]?.toUpperCase()}</span>
          <div className="min-w-0"><div className="truncate text-sm font-medium text-white">{user.name}</div><div className="truncate text-xs text-slate-500">{user.role === "admin" ? "Administrator" : user.email}</div></div>
        </div>
        <button onClick={bye} className="btn-ghost mt-3 w-full !py-2 text-xs"><LogOut size={14} /> Sign out</button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen lg:flex">
      <aside className="sticky top-0 hidden h-screen w-64 shrink-0 border-r border-white/[0.06] bg-ink-900/60 backdrop-blur-xl lg:block">{sidebar}</aside>
      <header className="sticky top-0 z-30 flex items-center justify-between border-b border-white/[0.06] bg-ink-950/85 px-4 py-3 backdrop-blur-lg lg:hidden">
        <Logo size={24} />
        <button onClick={() => setOpen(true)} className="rounded-lg p-2 text-slate-300 hover:bg-white/10" aria-label="Open menu"><Menu size={22} /></button>
      </header>
      {open && (
        <div className="fixed inset-0 z-50 lg:hidden" role="dialog" aria-modal="true">
          <div className="absolute inset-0 bg-black/70" onClick={() => setOpen(false)} />
          <div className="relative h-full w-72 max-w-[85%] border-r border-white/10 bg-ink-900">
            <button onClick={() => setOpen(false)} className="absolute right-3 top-4 rounded-lg p-1.5 text-slate-400 hover:bg-white/10" aria-label="Close menu"><X size={20} /></button>
            {sidebar}
          </div>
        </div>
      )}
      <main className="min-w-0 flex-1 px-4 py-6 sm:px-8 sm:py-8"><div className="mx-auto max-w-6xl"><Outlet /></div></main>
    </div>
  );
}

export function Protected({ children, admin }) {
  const { user, loading } = useAuth();
  if (loading) return null;
  if (!user) return <Navigate to="/login" replace />;
  if (admin && user.role !== "admin") return <Navigate to="/dashboard" replace />;
  return children;
}

import { Navigate } from "react-router-dom";
