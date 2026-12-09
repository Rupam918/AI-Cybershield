import { useEffect, useRef, useState } from 'react';
import { api } from '../api/client';
import Icon from './Icon';
import ScanResult from './ScanResult';
import { ErrorNote, PageHeader } from './ui';

const CFG = {
  url: { title: 'URL Scanner', icon: 'link', subtitle: 'Paste a web address. We analyse its structure with a Random-Forest model - the link is never opened or fetched.', placeholder: 'https://example.com/login', single: true, btn: 'Scan URL' },
  email: { title: 'Email Analyzer', icon: 'mail', subtitle: 'Paste the full email (subject + body). TF-IDF NLP features and a logistic-regression classifier estimate phishing probability.', placeholder: 'Subject: Action required…\n\nDear customer, …', btn: 'Analyze email' },
  sms: { title: 'SMS Scam Detector', icon: 'message', subtitle: 'Paste an SMS or WhatsApp-style message to check for scam patterns, fake rewards and OTP requests.', placeholder: 'Dear customer, your account will be blocked…', btn: 'Check message' },
};

export default function ScannerPage({ kind }) {
  const c = CFG[kind];
  const [value, setValue] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const [scan, setScan] = useState(null);
  const [samples, setSamples] = useState([]);
  const out = useRef(null);

  useEffect(() => { setValue(''); setScan(null); setErr(''); api.samples().then((s) => setSamples(s[kind] || [])).catch(() => {}); }, [kind]);

  const run = async (e) => {
    e?.preventDefault();
    setBusy(true); setErr('');
    try { const s = await api.scan(kind, value); setScan(s); setTimeout(() => out.current?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 80); }
    catch (ex) { setErr(ex.message); } finally { setBusy(false); }
  };

  return (
    <div>
      <PageHeader title={c.title} subtitle={c.subtitle} />
      <form onSubmit={run} className="card card-pad fade-up">
        <label className="label" htmlFor="scan-input">{c.single ? 'Website address' : 'Message text'}</label>
        {c.single
          ? <input id="scan-input" className="input font-mono" value={value} onChange={(e) => setValue(e.target.value)} placeholder={c.placeholder} maxLength={2048} autoComplete="off" spellCheck="false" />
          : <textarea id="scan-input" className="input h-44 resize-y font-mono text-[13px] leading-6" value={value} onChange={(e) => setValue(e.target.value)} placeholder={c.placeholder} maxLength={10000} />}
        <div className="mt-3 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2 text-xs text-slate-500"><Icon name="lock" className="h-3.5 w-3.5" />Never paste real passwords or OTPs - sensitive values are redacted automatically.{!c.single && <span className="ml-1 tabular-nums">{value.length}/10000</span>}</div>
          <button className="btn-primary" disabled={busy || !value.trim()}>{busy ? 'Analysing…' : <><Icon name={c.icon} className="h-4 w-4" />{c.btn}</>}</button>
        </div>
        {samples.length > 0 && (
          <div className="mt-4 border-t border-white/[0.06] pt-4">
            <div className="label">Demo mode - load a sample test case</div>
            <div className="flex flex-wrap gap-2">
              {samples.map((s, i) => <button type="button" key={i} onClick={() => { setValue(s.text); setScan(null); }} className={`chip hover:border-cyan-400/50 ${s.expected === 'malicious' ? 'text-red-200' : 'text-emerald-200'}`} title={s.text}>{s.expected === 'malicious' ? '⚠' : '✓'} {s.text.replace(/^Subject:\s*/, '').slice(0, 34)}…</button>)}
            </div>
          </div>
        )}
      </form>
      <div className="mt-4"><ErrorNote>{err}</ErrorNote></div>
      <div ref={out} className="mt-6 scroll-mt-4">{scan && <ScanResult scan={scan} />}</div>
    </div>
  );
}
