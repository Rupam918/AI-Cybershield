import { Link, useNavigate } from 'react-router-dom';
import { Suspense, lazy, useState } from 'react';
import Logo from '../components/Logo';
import TiltCard from '../components/TiltCard';
import Walkthrough from '../components/Walkthrough';
import { useAuth } from '../context/AuthContext';

const Shield3D = lazy(() => import('../components/Shield3D'));

const CHECKS = [
  ['Links', 'Spots look-alike domains, raw IP addresses, stacked subdomains and risky endings, without opening the page.'],
  ['Emails', 'Reads the wording for urgency, password requests and someone pretending to be your bank.'],
  ['SMS and WhatsApp', 'Flags fake rewards, OTP requests, KYC deadlines and courier-fee tricks, and checks every link inside.'],
];

const FLAGS = [
  ['Urgency', 'Rushes the reader before they think.'],
  ['OTP request', 'No real bank asks for it.'],
  ['Shortened link', 'Hides where it really goes.'],
];

const Specimen = () => (
  <div className="rounded-xl border border-ink/20 bg-white p-5 shadow-[6px_6px_0_rgba(15,23,32,.9)]">
    <div className="flex items-center justify-between border-b border-ink/10 pb-3 text-xs text-slate-500"><span className="font-mono">VM-HDFCBK</span><span>Today, 9:41 am</span></div>
    <p className="mt-4 text-[15px] leading-8 text-ink">
      Dear customer, your account will be <span className="mark">blocked today</span>. Complete KYC now at <span className="mark font-mono text-sm">bit.ly/hdfc-kyc9</span> and <span className="mark">share the OTP</span> you receive.
    </p>
  </div>
);

const SLIDES = [
  { title: 'Paste what you received', text: 'Copy the link, email or message and paste it in. OTPs, card numbers and passwords are blanked out before anything is analysed. Nothing is opened or visited.', visual: <div className="pb-2 pr-2"><Specimen /></div> },
  { title: 'We read it for red flags', text: 'Machine-learning models trained on real phishing links and scam messages look at the domain, the wording and the links inside.',
    visual: <div className="grid gap-3">{[['Link structure', 'Look-alike names, raw IPs, stacked subdomains'], ['Wording', 'Urgency, threats, requests for codes'], ['Embedded links', 'Shorteners and risky endings']].map(([t, d]) => <div key={t} className="rounded-lg border border-ink/[0.14] bg-navy-800 px-4 py-3"><div className="font-semibold text-ink">{t}</div><div className="text-sm text-slate-400">{d}</div></div>)}</div> },
  { title: 'You get a score and the reasons', text: 'A risk score from 0 to 100, how sure the model is, and the exact phrases that raised the alarm, so you can judge for yourself.',
    visual: <div className="rounded-xl border border-ink/20 bg-white p-5"><div className="flex items-center justify-between rounded-lg bg-red-400/10 px-4 py-3"><div><div className="text-sm font-semibold text-red-300">High Risk</div><div className="text-xs text-slate-400">3 red flags found</div></div><div className="font-display text-4xl font-bold tabular-nums text-red-300">94<span className="text-base font-medium text-slate-500">/100</span></div></div>
      <ul className="mt-4 space-y-2.5">{FLAGS.map(([t, d]) => <li key={t} className="flex gap-3 text-sm"><span aria-hidden="true" className="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-red-400" /><span><b className="font-semibold text-ink">{t}.</b> <span className="text-slate-400">{d}</span></span></li>)}</ul></div> },
  { title: 'Know what to do next', text: 'Each result tells you the safe next step. If you already lost money, call the national cybercrime helpline 1930 right away and report at cybercrime.gov.in.',
    visual: <ol className="space-y-3">{['Do not tap the link or reply.', 'Block the sender and delete the message.', 'Check with your bank through its official app.', 'Lost money? Call 1930 immediately.'].map((t, k) => <li key={t} className="flex items-center gap-3 rounded-lg border border-ink/[0.14] bg-navy-800 px-4 py-3 text-ink"><span className="grid h-6 w-6 shrink-0 place-items-center rounded-full bg-ink text-xs font-bold text-white">{k + 1}</span>{t}</li>)}</ol> },
];

export default function Landing() {
  const { user, demo } = useAuth();
  const nav = useNavigate();
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const tryDemo = async () => { setBusy(true); setErr(''); try { await demo(); nav('/dashboard'); } catch (e) { setErr(e.message); setBusy(false); } };

  return (
    <div className="bg-navy-950">
      <header className="mx-auto flex max-w-6xl items-center justify-between px-5 py-5">
        <Logo />
        <nav className="flex items-center gap-2">
          <a href="#how" className="hidden px-3 text-sm font-medium text-slate-300 hover:text-ink sm:block">How it works</a>
          <a href="#checks" className="hidden px-3 text-sm font-medium text-slate-300 hover:text-ink sm:block">What it checks</a>
          {user ? <Link to="/dashboard" className="btn-primary">Open dashboard</Link> : <><Link to="/login" className="btn-ghost">Sign in</Link><Link to="/register" className="btn-primary hidden sm:inline-flex">Create account</Link></>}
        </nav>
      </header>

      <section className="mx-auto grid max-w-6xl items-center gap-6 px-5 pb-16 pt-6 lg:grid-cols-[1.05fr_1fr] lg:pt-10">
        <div>
          <h1 className="h-display text-5xl leading-[1.02] sm:text-7xl">Paste it before you tap it.</h1>
          <p className="mt-6 max-w-lg text-lg leading-relaxed text-slate-300">Got a message about a blocked account, a prize or a delivery fee? Paste the link, email or SMS here. You get a risk score from 0 to 100 and the exact words that gave it away.</p>
          <div className="mt-8 flex flex-wrap gap-3">
            <button className="btn-primary !px-6 !py-3" onClick={tryDemo} disabled={busy}>{busy ? 'Opening…' : 'Try it with sample messages'}</button>
            <Link to="/register" className="btn-ghost !px-6 !py-3">Create account</Link>
          </div>
          {err && <p role="alert" className="mt-3 text-sm text-red-300">{err}</p>}
          <p className="mt-5 max-w-md text-sm text-slate-500">Nothing you paste is opened or visited. OTPs and card numbers are blanked out before analysis.</p>
        </div>
        <div className="relative mx-auto aspect-square w-full max-w-[34rem]">
          <Suspense fallback={null}><Shield3D className="absolute inset-0" /></Suspense>
        </div>
      </section>

      <section id="how" className="mx-auto max-w-6xl px-5 pb-20">
        <Walkthrough slides={SLIDES} />
      </section>

      <section id="checks" className="border-y border-ink/[0.12] bg-white">
        <div className="mx-auto grid max-w-6xl gap-5 px-5 py-16 md:grid-cols-3" style={{ perspective: '1000px' }}>
          {CHECKS.map(([t, d]) => <TiltCard key={t} className="rounded-xl border border-ink/[0.14] bg-navy-950 p-6"><h2 className="font-display text-xl font-bold text-ink">{t}</h2><p className="mt-2 text-[15px] leading-relaxed text-slate-400">{d}</p></TiltCard>)}
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-5 py-16">
        <div className="grid gap-8 lg:grid-cols-2">
          <div><h2 className="h-display text-3xl">Every verdict shows its reasons</h2><p className="mt-3 max-w-md leading-relaxed text-slate-400">You see which phrases were marked, how sure the model is, and what to do next. Keep a history of your checks and download any result as a PDF.</p></div>
          <div className="flex flex-col items-start justify-center gap-3 lg:items-end">
            <button className="btn-primary !px-6 !py-3" onClick={tryDemo} disabled={busy}>Try it with sample messages</button>
            <p className="text-sm text-slate-500">No sign-up needed for the sample account.</p>
          </div>
        </div>
      </section>
      <footer className="border-t border-ink/[0.12] px-5 py-6 text-center text-xs text-slate-500">Results are estimates and can be wrong. When in doubt, contact the company through its official app or website.</footer>
    </div>
  );
}
