import { Link, useNavigate } from 'react-router-dom';
import { Suspense, lazy, useRef, useState } from 'react';
import { motion, useScroll, useTransform } from 'framer-motion';
import Counter from '../components/Counter';
import Footer from '../components/Footer';
import Icon from '../components/Icon';
import Logo from '../components/Logo';
import PageTransition from '../components/PageTransition';
import Reveal from '../components/Reveal';
import TiltCard from '../components/TiltCard';
import Walkthrough from '../components/Walkthrough';
import { useAuth } from '../context/AuthContext';

const Shield3D = lazy(() => import('../components/Shield3D'));

const FLAGS = [
  ['Urgency', 'Rushes the reader before they think.'],
  ['OTP request', 'No real bank asks for it.'],
  ['Shortened link', 'Hides where it really goes.'],
];

const FEED = [
  ['paypa1-secure.top', 'High Risk'], ['wikipedia.org', 'Safe'], ['Your KYC expires today, update now', 'High Risk'], ['github.com/user/repo', 'Safe'],
  ['You won Rs 50,000! Claim at bit.ly/x9', 'High Risk'], ['amazon-refund.help/login', 'High Risk'], ['irctc.co.in', 'Safe'], ['Parcel held at customs, pay fee', 'High Risk'],
];

const Specimen = () => (
  <div className="brackets rounded-xl border border-ink/[0.14] bg-navy-950/60 p-5 shadow-[0_0_50px_-20px_rgba(77,134,255,.9)]">
    <div className="flex items-center justify-between border-b border-ink/10 pb-3 text-xs text-slate-500"><span className="font-mono">VM-HDFCBK</span><span>Today, 9:41 am</span></div>
    <p className="mt-4 text-[15px] leading-8 text-slate-200">
      Dear customer, your account will be <span className="mark">blocked today</span>. Complete KYC now at <span className="mark font-mono text-sm">bit.ly/hdfc-kyc9</span> and <span className="mark">share the OTP</span> you receive.
    </p>
  </div>
);

const SLIDES = [
  { title: 'Paste what you received', text: 'Copy the link, email or message and paste it in. OTPs, card numbers and passwords are blanked out before anything is analysed. Nothing is opened or visited.', visual: <Specimen /> },
  { title: 'We read it for red flags', text: 'Machine-learning models trained on real phishing links and scam messages look at the domain, the wording and the links inside.',
    visual: <div className="grid gap-3">{[['Link structure', 'Look-alike names, raw IPs, stacked subdomains'], ['Wording', 'Urgency, threats, requests for codes'], ['Embedded links', 'Shorteners and risky endings']].map(([t, d]) => <div key={t} className="rounded-xl border border-ink/[0.1] bg-ink/[0.04] px-4 py-3"><div className="font-semibold text-ink">{t}</div><div className="text-sm text-slate-400">{d}</div></div>)}</div> },
  { title: 'You get a score and the reasons', text: 'A risk score from 0 to 100, how sure the model is, and the exact phrases that raised the alarm, so you can judge for yourself.',
    visual: <div className="brackets rounded-xl border border-ink/[0.12] bg-navy-950/60 p-5"><div className="flex items-center justify-between rounded-lg border border-red-400/30 bg-red-400/10 px-4 py-3"><div><div className="text-sm font-semibold text-red-300">High Risk</div><div className="text-xs text-slate-400">3 red flags found</div></div><div className="font-display text-4xl font-bold tabular-nums text-red-300">94<span className="text-base font-medium text-slate-500">/100</span></div></div>
      <ul className="mt-4 space-y-2.5">{FLAGS.map(([t, d]) => <li key={t} className="flex gap-3 text-sm"><span aria-hidden="true" className="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-red-400 shadow-[0_0_10px_rgba(248,113,113,.9)]" /><span><b className="font-semibold text-ink">{t}.</b> <span className="text-slate-400">{d}</span></span></li>)}</ul></div> },
  { title: 'Know what to do next', text: 'Each result tells you the safe next step. If you already lost money, call the national cybercrime helpline 1930 right away and report at cybercrime.gov.in.',
    visual: <ol className="space-y-3">{['Do not tap the link or reply.', 'Block the sender and delete the message.', 'Check with your bank through its official app.', 'Lost money? Call 1930 immediately.'].map((t, k) => <li key={t} className="flex items-center gap-3 rounded-xl border border-ink/[0.1] bg-ink/[0.04] px-4 py-3 text-ink"><span className="grid h-6 w-6 shrink-0 place-items-center rounded-full bg-cyan-400 text-xs font-bold text-white">{k + 1}</span>{t}</li>)}</ol> },
];

const CHIPS = [
  ['paypa1-secure.top', 'High Risk 97', 'text-red-300 border-red-400/40', 'left-0 top-10 sm:-left-4', -70],
  ['wikipedia.org', 'Safe 4', 'text-emerald-300 border-emerald-400/40', 'right-0 top-1/3 sm:-right-2', -140],
  ['KYC update! bit.ly/x9', 'High Risk 81', 'text-red-300 border-red-400/40', 'bottom-16 left-2', -40],
];

export default function Landing() {
  const { user, demo } = useAuth();
  const nav = useNavigate();
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const tryDemo = async () => { setBusy(true); setErr(''); try { await demo(); nav('/dashboard'); } catch (e) { setErr(e.message); setBusy(false); } };

  const hero = useRef(null);
  const { scrollYProgress } = useScroll({ target: hero, offset: ['start start', 'end start'] });
  const yShield = useTransform(scrollYProgress, [0, 1], [0, 120]);
  const yText = useTransform(scrollYProgress, [0, 1], [0, 60]);
  const yFloor = useTransform(scrollYProgress, [0, 1], [0, -40]);
  const fade = useTransform(scrollYProgress, [0, 0.9], [1, 0.2]);
  const chipY = [useTransform(scrollYProgress, [0, 1], [0, -70]), useTransform(scrollYProgress, [0, 1], [0, 40]), useTransform(scrollYProgress, [0, 1], [0, -120])];

  return (
    <PageTransition className="relative z-10">
      <header className="fixed inset-x-0 top-3 z-40 px-3 sm:px-5">
        <div className="mx-auto flex max-w-6xl items-center justify-between rounded-2xl border border-ink/[0.1] bg-navy-900/55 px-4 py-2.5 shadow-[0_20px_50px_-20px_rgba(0,0,0,.9),inset_0_1px_0_rgba(255,255,255,.06)] backdrop-blur-xl">
          <Logo size={28} />
          <nav className="flex items-center gap-1">
            <a href="#how" className="hidden rounded-lg px-3 py-2 text-sm font-semibold text-slate-400 transition hover:text-ink sm:block">How it works</a>
            <a href="#checks" className="hidden rounded-lg px-3 py-2 text-sm font-semibold text-slate-400 transition hover:text-ink sm:block">What it checks</a>
            {user ? <Link to="/dashboard" className="btn-primary !py-2">Open dashboard</Link> : <><Link to="/login" className="btn-ghost !py-2">Sign in</Link><Link to="/register" className="btn-primary hidden !py-2 sm:inline-flex">Create account</Link></>}
          </nav>
        </div>
      </header>

      <section ref={hero} className="relative mx-auto grid min-h-[100svh] max-w-6xl items-center gap-4 px-5 pb-24 pt-32 lg:grid-cols-[1.05fr_1fr]">
        <motion.div style={{ y: yText, opacity: fade }}>
          <div className="chip border-cyan-300/30 bg-cyan-400/10 text-cyan-200"><span className="h-1.5 w-1.5 animate-pulseDot rounded-full bg-cyan-300" />Scans links, emails and SMS. Opens nothing.</div>
          <h1 className="h-display mt-6 text-5xl leading-[0.98] sm:text-7xl">Paste it before <span className="text-glow">you tap it.</span></h1>
          <p className="mt-6 max-w-lg text-lg leading-relaxed text-slate-300">Got a message about a blocked account, a prize or a delivery fee? Paste the link, email or SMS here. You get a risk score from 0 to 100 and the exact words that gave it away.</p>
          <div className="mt-9 flex flex-wrap gap-3">
            <button className="btn-primary !px-7 !py-3.5 text-base" onClick={tryDemo} disabled={busy}>{busy ? 'Opening…' : 'Try it with sample messages'}</button>
            <Link to="/register" className="btn-ghost !px-7 !py-3.5 text-base">Create account</Link>
          </div>
          {err && <p role="alert" className="mt-3 text-sm text-red-300">{err}</p>}
          <p className="mt-5 max-w-md text-sm text-slate-500">OTPs and card numbers are blanked out before analysis.</p>
        </motion.div>

        <div className="relative mx-auto aspect-square w-full max-w-[34rem]">
          <motion.div style={{ y: yFloor }} className="pointer-events-none absolute inset-x-[-10%] bottom-[-6%] h-[46%] overflow-hidden"><div className="grid-floor h-full w-full" /></motion.div>
          <motion.div style={{ y: yShield }} className="absolute inset-0"><Suspense fallback={null}><Shield3D className="absolute inset-0" /></Suspense></motion.div>
          {CHIPS.map(([t, v, c, pos], i) => (
            <motion.div key={t} style={{ y: chipY[i] }} className={`absolute ${pos} hidden sm:block`}>
              <motion.div animate={{ y: [0, -8, 0] }} transition={{ duration: 5 + i, repeat: Infinity, ease: 'easeInOut', delay: i * 0.6 }}
                className={`rounded-xl border bg-navy-900/70 px-3 py-2 text-xs shadow-xl backdrop-blur-md ${c}`}><div className="font-mono">{t}</div><div className="mt-0.5 text-[10px] opacity-80">{v}</div></motion.div>
            </motion.div>
          ))}
        </div>
      </section>

      <div className="relative overflow-hidden border-y border-ink/[0.08] bg-navy-950/50 py-3.5 backdrop-blur" aria-label="Examples of what gets flagged">
        <div className="flex w-max animate-marquee gap-3 pr-3">
          {[...FEED, ...FEED].map(([t, v], i) => (
            <span key={i} className={`flex shrink-0 items-center gap-2 rounded-full border px-3.5 py-1.5 text-xs ${v === 'Safe' ? 'border-emerald-400/25 text-emerald-300' : 'border-red-400/25 text-red-300'}`}>
              <span className={`h-1.5 w-1.5 rounded-full ${v === 'Safe' ? 'bg-emerald-400' : 'bg-red-400'}`} /><span className="font-mono">{t}</span><span className="opacity-70">{v}</span>
            </span>
          ))}
        </div>
      </div>

      <section id="how" className="mx-auto max-w-6xl px-5 pb-8 pt-24">
        <Reveal><h2 className="h-display max-w-xl text-4xl sm:text-5xl">From paste to verdict in four steps</h2></Reveal>
        <Reveal delay={0.1} className="mt-10"><Walkthrough slides={SLIDES} /></Reveal>
      </section>

      <section id="checks" className="mx-auto max-w-6xl px-5 py-20">
        <Reveal><h2 className="h-display max-w-xl text-4xl sm:text-5xl">One place for every kind of scam message</h2></Reveal>
        <div className="mt-10 grid gap-5 md:grid-cols-6" style={{ perspective: '1100px' }}>
          {[
            ['link', 'Links', 'Spots look-alike domains, raw IP addresses, stacked subdomains and risky endings, without opening the page.', 'md:col-span-2'],
            ['mail', 'Emails', 'Reads the wording for urgency, password requests and someone pretending to be your bank.', 'md:col-span-2'],
            ['message', 'SMS and WhatsApp', 'Flags fake rewards, OTP requests, KYC deadlines and courier-fee tricks, and checks every link inside.', 'md:col-span-2'],
          ].map(([ic, t, d, span], i) => (
            <Reveal key={t} delay={i * 0.08} className={span}>
              <TiltCard className="card card-pad h-full">
                <span style={{ transform: 'translateZ(30px)' }} className="grid h-12 w-12 place-items-center rounded-xl bg-cyan-400/15 text-cyan-200 shadow-[0_0_30px_-6px_rgba(77,134,255,.9)]"><Icon name={ic} className="h-6 w-6" /></span>
                <h3 style={{ transform: 'translateZ(22px)' }} className="mt-5 font-display text-2xl font-bold text-ink">{t}</h3>
                <p style={{ transform: 'translateZ(12px)' }} className="mt-2 leading-relaxed text-slate-400">{d}</p>
              </TiltCard>
            </Reveal>
          ))}
          <Reveal delay={0.1} className="md:col-span-4">
            <div className="card card-pad h-full">
              <h3 className="font-display text-2xl font-bold text-ink">Every verdict shows its reasons</h3>
              <p className="mt-2 max-w-lg leading-relaxed text-slate-400">The phrases that raised the alarm are marked in the message, with how sure the model is and what to do next. Keep a history of your checks and download any result as a PDF.</p>
            </div>
          </Reveal>
          <Reveal delay={0.18} className="md:col-span-2">
            <div className="card card-pad h-full"><h3 className="font-display text-2xl font-bold text-ink">Private by design</h3><p className="mt-2 leading-relaxed text-slate-400">Links are never visited. OTPs and card numbers are removed before analysis.</p></div>
          </Reveal>
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-5 pb-20">
        <Reveal>
          <div className="card brackets grid gap-8 p-8 text-center sm:grid-cols-3 sm:p-12">
            {[[35, '', 'signals checked on every link'], [25000, '+', 'real links and messages used in training'], [0, '', 'pages ever opened']].map(([n, s, l]) => (
              <div key={l}><div className="font-display text-5xl font-bold text-glow sm:text-6xl"><Counter to={n} suffix={s} /></div><p className="mt-2 text-sm text-slate-400">{l}</p></div>
            ))}
          </div>
        </Reveal>
      </section>

      <section className="relative overflow-hidden px-5 pb-8 pt-10">
        <Reveal>
          <div className="relative mx-auto max-w-4xl overflow-hidden rounded-3xl border border-cyan-300/20 bg-gradient-to-b from-cyan-500/20 to-navy-900/60 px-6 py-16 text-center backdrop-blur-xl sm:px-12">
            <div className="pointer-events-none absolute inset-x-0 bottom-0 h-40 opacity-60"><div className="grid-floor h-full w-full" /></div>
            <h2 className="h-display relative text-4xl sm:text-5xl">Got a suspicious message right now?</h2>
            <p className="relative mx-auto mt-4 max-w-md text-slate-300">Open the sample account and paste it in. It takes about ten seconds.</p>
            <button className="btn-primary relative mt-8 !px-8 !py-3.5 text-base" onClick={tryDemo} disabled={busy}>Check a message now</button>
          </div>
        </Reveal>
      </section>
      <Footer />
    </PageTransition>
  );
}
