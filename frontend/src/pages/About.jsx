import { useEffect, useState } from 'react';
import { api } from '../api/client';
import Icon from '../components/Icon';
import { PageHeader } from '../components/ui';

const Box = ({ x, y, w = 150, h = 54, title, sub, c = '#22d3ee' }) => (
  <g><rect x={x} y={y} width={w} height={h} rx="10" fill="#0e1a36" stroke={c} strokeOpacity=".6" /><text x={x + w / 2} y={y + 23} textAnchor="middle" fill="#fff" fontSize="12" fontWeight="600">{title}</text><text x={x + w / 2} y={y + 40} textAnchor="middle" fill="#94a3b8" fontSize="10">{sub}</text></g>
);
const Arrow = ({ d }) => <path d={d} stroke="#22d3ee" strokeOpacity=".7" strokeWidth="1.5" fill="none" markerEnd="url(#ar)" />;

function Architecture() {
  return (
    <svg viewBox="0 0 820 330" className="w-full" role="img" aria-label="System architecture diagram">
      <defs><marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#22d3ee" /></marker></defs>
      <Box x={10} y={20} title="React + Tailwind" sub="10 pages · Chart.js" c="#3b82f6" />
      <Box x={10} y={130} title="User input" sub="URL · email · SMS" c="#94a3b8" />
      <Arrow d="M85 130 L85 76" />
      <Arrow d="M160 47 L225 47" />
      <Box x={230} y={20} title="FastAPI REST API" sub="JWT · rate limit · CORS" />
      <Arrow d="M380 47 L445 47" />
      <Box x={450} y={20} title="Sanitiser" sub="validate · redact OTP/card" c="#fbbf24" />
      <Arrow d="M525 74 L525 120" />
      <Box x={450} y={125} title="Analyzer" sub="orchestrates a report" />
      <Arrow d="M450 152 L400 152" />
      <Box x={230} y={125} title="SQLite" sub="users · scans · feedback" c="#a78bfa" />
      <Arrow d="M525 179 L525 215" /><Arrow d="M525 179 L330 215" /><Arrow d="M525 179 L720 215" />
      <Box x={255} y={220} w={150} title="URL model" sub="35 features → RandomForest" c="#34d399" />
      <Box x={450} y={220} w={150} title="Email model" sub="TF-IDF → LogReg" c="#34d399" />
      <Box x={645} y={220} w={150} title="SMS model" sub="TF-IDF → LogReg" c="#34d399" />
      <Box x={450} y={290} w={150} h={36} title="Explainer" sub="" c="#f87171" />
      <text x="690" y="60" fill="#64748b" fontSize="10">No URL is ever fetched</text>
      <text x="690" y="75" fill="#64748b" fontSize="10">(static analysis only)</text>
    </svg>
  );
}

const Step = ({ n, t, d }) => <div className="flex gap-3"><span className="grid h-7 w-7 shrink-0 place-items-center rounded-full bg-cyan-400/15 text-xs font-semibold text-cyan-300">{n}</span><div><div className="text-sm font-medium text-white">{t}</div><div className="text-sm text-slate-400">{d}</div></div></div>;

export default function About() {
  const [m, setM] = useState(null);
  useEffect(() => { api.modelInfo().then(setM).catch(() => {}); }, []);
  const S = ({ title, children }) => <section className="card card-pad mt-4"><h2 className="mb-3 font-display text-lg text-white">{title}</h2>{children}</section>;
  const Metric = ({ name, x }) => x && <div className="rounded-xl border border-white/[0.07] bg-navy-900/60 p-4"><div className="text-xs uppercase tracking-wider text-slate-500">{name}</div><div className="mt-1 text-xs text-slate-400">{x.algorithm}</div>
    <div className="mt-3 grid grid-cols-4 gap-2 text-center">{[['Acc', x.metrics.accuracy], ['Prec', x.metrics.precision], ['Rec', x.metrics.recall], ['F1', x.metrics.f1]].map(([k, v]) => <div key={k}><div className="font-display text-lg text-white">{(v * 100).toFixed(1)}</div><div className="text-[10px] text-slate-500">{k} %</div></div>)}</div>
    {x.independent_check && <div className="mt-3 border-t border-white/[0.06] pt-2 text-xs text-slate-400">Independent hand-written cases: <b className="text-white">{x.independent_check.correct}/{x.independent_check.n}</b> correct</div>}</div>;
  return (
    <div>
      <PageHeader title="About AI CyberShield" subtitle="An explainable, defensive phishing-detection platform - final-year B.Tech Cybersecurity project." />
      <div className="card card-pad"><Architecture /></div>

      <S title="How the AI works">
        <div className="grid gap-5 md:grid-cols-2">
          <div className="space-y-4"><h3 className="text-sm font-semibold text-cyan-300">URL model</h3>
            <Step n="1" t="Static feature extraction" d="35 numeric features: length, dots, hyphens, IP host, '@', punycode, risky TLD, shortener, sensitive keywords, brand look-alikes (leet / typosquat), entropy, path depth …" />
            <Step n="2" t="Random-Forest classifier" d="250 trees vote; probability × 100 = risk score. Tree agreement feeds the separate confidence value." />
            <Step n="3" t="Perturbation explainer" d="Each feature is swapped for its typical legitimate value; the drop in probability is that feature's impact." /></div>
          <div className="space-y-4"><h3 className="text-sm font-semibold text-cyan-300">Email & SMS models</h3>
            <Step n="1" t="NLP preprocessing" d="Lower-casing; URLs, amounts and long numbers become placeholders; TF-IDF on 1-2 word n-grams plus style features." />
            <Step n="2" t="Logistic regression" d="Linear model → each phrase's contribution to the decision is exact and can be highlighted in the text." />
            <Step n="3" t="Link fusion" d="Each link in the text is scored by the URL model; a clearly malicious link raises the overall risk." /></div>
        </div>
        <p className="mt-4 text-sm text-slate-400">Regex rules (urgency, credential/OTP requests, threats …) are shown separately as <i>tactic labels</i> to explain the result in plain language. They are not the classifier.</p>
      </S>

      <S title="Model performance & honesty note">
        {m?.disclaimer && <div className="mb-4 rounded-xl border border-amber-400/30 bg-amber-400/10 p-3.5 text-sm text-amber-200">{m.disclaimer}</div>}
        <div className="grid gap-4 md:grid-cols-3"><Metric name="URL" x={m?.models?.url} /><Metric name="Email" x={m?.models?.email} /><Metric name="SMS" x={m?.models?.sms} /></div>
        <p className="mt-3 text-xs text-slate-500">Hold-out scores come from synthetic template data and are optimistic. To get meaningful numbers, retrain on real datasets (PhishTank / OpenPhish, UCI SMS Spam, public phishing e-mail corpora) with <code className="text-cyan-300">python -m ml.train --urls … --sms … --emails …</code>.</p>
      </S>

      <div className="mt-4 grid gap-4 md:grid-cols-2">
        <S title="Security by design"><ul className="space-y-2 text-sm text-slate-300">{['bcrypt password hashing; JWT sessions; rate limiting', 'URLs are never fetched or resolved - no SSRF surface', 'OTPs, card numbers and password values are redacted before analysis and storage', 'Inputs validated; only http/https/ftp links accepted; parameterised SQL', 'Suspicious links are defanged and never rendered as clickable', 'Per-user data isolation; admin routes role-protected'].map((x) => <li key={x} className="flex gap-2"><Icon name="check" className="mt-0.5 h-4 w-4 shrink-0 text-emerald-300" />{x}</li>)}</ul></S>
        <S title="Limitations"><ul className="space-y-2 text-sm text-slate-300">{['Demo models trained on synthetic data - not production-grade', 'Content of pages, redirects, domain age and reputation are not checked', 'False positives (legit urgent mails) and false negatives (well-crafted phishing) happen', 'Mostly English with Indian-context phrases; other languages are weak', 'Attackers can adapt to a known model'].map((x) => <li key={x} className="flex gap-2"><Icon name="alert" className="mt-0.5 h-4 w-4 shrink-0 text-amber-300" />{x}</li>)}</ul></S>
      </div>
      <S title="Future scope"><div className="grid gap-2 text-sm text-slate-300 sm:grid-cols-2">{['Train on real corpora with proper cross-validation and calibration', 'Transformer / multilingual models (DistilBERT, IndicBERT)', 'Safe sandboxed enrichment: WHOIS age, TLS data, threat-intel feeds (with SSRF guards)', 'Browser extension and mobile share-sheet integration', 'Email header / SPF-DKIM-DMARC analysis and attachment static scanning', 'Feedback-driven retraining (active learning) and drift monitoring', 'PostgreSQL, Redis rate limiting and containerised deployment'].map((x) => <div key={x} className="flex gap-2"><span className="text-cyan-300">→</span>{x}</div>)}</div></S>
      <S title="Tech stack"><div className="flex flex-wrap gap-2">{['React 18', 'Tailwind CSS', 'Chart.js', 'Vite', 'FastAPI', 'Python 3', 'scikit-learn', 'Pandas', 'NumPy', 'SQLite', 'bcrypt', 'JWT', 'ReportLab'].map((x) => <span key={x} className="chip">{x}</span>)}</div></S>
    </div>
  );
}
