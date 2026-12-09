import { Link, useNavigate } from 'react-router-dom';
import { useState } from 'react';
import Icon from '../components/Icon';
import Logo from '../components/Logo';
import { useAuth } from '../context/AuthContext';

const FEATURES = [
  ['link', 'Phishing URL Detector', 'Random-Forest model over 35 lexical features: look-alike domains, IP hosts, deep subdomains, risky TLDs.'],
  ['mail', 'Email Phishing Analyzer', 'TF-IDF NLP + logistic regression. Highlights urgency, credential requests and impersonation phrases.'],
  ['message', 'SMS Scam Detector', 'Catches fake rewards, OTP requests, KYC and courier-fee scams, and checks every embedded link.'],
  ['eye', 'Explainable AI', 'Every verdict lists the indicators that pushed the score up or down - no black box.'],
  ['chart', 'Security Dashboard', 'Scan history, threat distribution and statistics, plus downloadable PDF reports.'],
  ['book', 'Awareness Center', 'Short guides on phishing, OTP scams, password safety and payment fraud.'],
];

export default function Landing() {
  const { user, demo } = useAuth();
  const nav = useNavigate();
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const tryDemo = async () => { setBusy(true); setErr(''); try { await demo(); nav('/dashboard'); } catch (e) { setErr(e.message); setBusy(false); } };

  return (
    <div className="relative overflow-hidden bg-navy-950">
      <div className="grid-bg pointer-events-none absolute inset-0 [mask-image:radial-gradient(ellipse_at_top,black,transparent_70%)]" />
      <div className="pointer-events-none absolute -top-40 left-1/2 h-96 w-[48rem] -translate-x-1/2 rounded-full bg-cyan-500/20 blur-[120px]" />
      <header className="relative mx-auto flex max-w-6xl items-center justify-between px-5 py-5">
        <Logo />
        <nav className="flex items-center gap-2">
          <a href="#features" className="hidden px-3 text-sm text-slate-400 hover:text-white sm:block">Features</a>
          <a href="#how" className="hidden px-3 text-sm text-slate-400 hover:text-white sm:block">How it works</a>
          {user ? <Link to="/dashboard" className="btn-primary">Open dashboard</Link> : <><Link to="/login" className="btn-ghost">Sign in</Link><Link to="/register" className="btn-primary hidden sm:inline-flex">Get started</Link></>}
        </nav>
      </header>

      <section className="relative mx-auto grid max-w-6xl items-center gap-10 px-5 pb-20 pt-10 lg:grid-cols-2 lg:pt-16">
        <div className="fade-up">
          <span className="chip border-cyan-400/30 text-cyan-200"><span className="h-1.5 w-1.5 animate-glow rounded-full bg-cyan-400" />Defensive cybersecurity · Explainable AI</span>
          <h1 className="h-display mt-5 text-4xl leading-[1.08] sm:text-6xl">Spot phishing <span className="bg-gradient-to-r from-cyan-300 to-blue-500 bg-clip-text text-transparent">before it spots you.</span></h1>
          <p className="mt-5 max-w-xl text-lg text-slate-400">AI CyberShield analyses URLs, emails and SMS messages with machine learning, scores the threat from 0 to 100 and tells you exactly <i>why</i> - without ever opening the link.</p>
          <div className="mt-8 flex flex-wrap gap-3">
            <button className="btn-primary !px-6 !py-3" onClick={tryDemo} disabled={busy}>{busy ? 'Starting…' : 'Try live demo'}</button>
            <Link to="/register" className="btn-ghost !px-6 !py-3">Create free account</Link>
          </div>
          {err && <p className="mt-3 text-sm text-red-300">{err}</p>}
          <p className="mt-4 text-xs text-slate-500">Demo mode uses a model trained on synthetic data - for learning and evaluation, not production defence.</p>
        </div>

        <div className="relative mx-auto h-[22rem] w-[22rem] max-w-full sm:h-[26rem] sm:w-[26rem]" aria-hidden="true">
          <div className="absolute inset-0 rounded-full border border-cyan-400/20" /><div className="absolute inset-8 rounded-full border border-cyan-400/20" /><div className="absolute inset-16 rounded-full border border-cyan-400/20" />
          <div className="absolute inset-0 animate-sweep rounded-full" style={{ background: 'conic-gradient(from 0deg, rgba(34,211,238,0) 0deg, rgba(34,211,238,.35) 60deg, rgba(34,211,238,0) 61deg)' }} />
          <div className="absolute inset-0 grid place-items-center"><div className="grid h-28 w-28 place-items-center rounded-3xl border border-cyan-400/40 bg-navy-850 shadow-[0_0_60px_-10px_rgba(34,211,238,.7)]"><Logo size={64} text={false} /></div></div>
          {[['paypa1-secure.top', 97, 'High Risk', 'text-red-300 border-red-400/40', 'left-0 top-6'], ['wikipedia.org', 4, 'Safe', 'text-emerald-300 border-emerald-400/40', 'right-0 top-24'], ['KYC update! bit.ly/x9', 81, 'High Risk', 'text-red-300 border-red-400/40', 'left-2 bottom-16'], ['hr@company.in', 18, 'Safe', 'text-emerald-300 border-emerald-400/40', 'right-4 bottom-4']].map(([t, s, v, c, pos], i) => (
            <div key={t} className={`absolute ${pos} animate-floaty rounded-xl border bg-navy-900/90 px-3 py-2 text-xs shadow-xl ${c}`} style={{ animationDelay: `${i * 0.7}s` }}><div className="font-mono">{t}</div><div className="mt-0.5 text-[10px] opacity-80">{v} · {s}/100</div></div>
          ))}
        </div>
      </section>

      <section id="features" className="relative mx-auto max-w-6xl px-5 py-16">
        <h2 className="h-display text-center text-3xl">Everything in one defensive toolkit</h2>
        <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map(([i, t, d]) => <div key={t} className="card card-pad transition hover:-translate-y-1 hover:border-cyan-400/30"><span className="grid h-10 w-10 place-items-center rounded-xl bg-cyan-400/10 text-cyan-300"><Icon name={i} /></span><h3 className="mt-4 font-display text-lg text-white">{t}</h3><p className="mt-1.5 text-sm text-slate-400">{d}</p></div>)}
        </div>
      </section>

      <section id="how" className="relative mx-auto max-w-6xl px-5 py-16">
        <h2 className="h-display text-center text-3xl">How it works</h2>
        <div className="mt-10 grid gap-4 md:grid-cols-3">
          {[['1', 'Paste', 'Submit a URL, email or message. Secrets such as OTPs and card numbers are redacted first.'], ['2', 'Analyse', 'Features are extracted statically and fed to scikit-learn models. Nothing is fetched or executed.'], ['3', 'Understand', 'Get a 0-100 risk score, separate confidence, highlighted phrases and what to do next.']].map(([n, t, d]) => <div key={n} className="card card-pad"><div className="font-display text-4xl text-cyan-400/40">{n}</div><h3 className="mt-2 font-display text-xl text-white">{t}</h3><p className="mt-1 text-sm text-slate-400">{d}</p></div>)}
        </div>
      </section>

      <section className="relative mx-auto max-w-4xl px-5 pb-20">
        <div className="card card-pad text-center" style={{ boxShadow: '0 0 80px -40px #22d3ee' }}>
          <h2 className="h-display text-2xl">Ready to evaluate?</h2>
          <p className="mx-auto mt-2 max-w-xl text-sm text-slate-400">One click opens a demo account pre-loaded with sample test cases for URLs, emails and SMS.</p>
          <button className="btn-primary mt-5 !px-6 !py-3" onClick={tryDemo} disabled={busy}>Launch demo</button>
        </div>
      </section>
      <footer className="relative border-t border-white/[0.06] px-5 py-6 text-center text-xs text-slate-500">AI CyberShield · B.Tech Cybersecurity project · Static analysis only - detections can be wrong; always verify through official channels.</footer>
    </div>
  );
}
