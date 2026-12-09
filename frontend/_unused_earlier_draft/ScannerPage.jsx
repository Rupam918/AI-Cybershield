import { useEffect, useRef, useState } from "react";
import { Eraser, FlaskConical, ScanSearch, ShieldQuestion } from "lucide-react";
import { api } from "../lib/api";
import { ErrorNote, PageHeader, Spinner } from "./ui";
import ResultPanel from "./ResultPanel";

const CONFIG = {
  url: { title: "AI Phishing URL Scanner", icon: "Globe", sub: "Paste any website address. The URL is analysed structurally - it is never opened, resolved or fetched.", label: "Website URL", placeholder: "https://secure-login.example-bank.xyz/verify", max: 2048, rows: 1, cta: "Scan URL" },
  email: { title: "AI Email Phishing Analyzer", icon: "Mail", sub: "Paste the email text (headers optional). NLP finds urgency, credential requests, fake offers and risky links.", label: "Email content", placeholder: "Subject: Action required...\n\nDear customer, your account has been suspended...", max: 20000, rows: 11, cta: "Analyze email" },
  sms: { title: "AI SMS & WhatsApp Scam Detector", icon: "Msg", sub: "Paste an SMS or WhatsApp message to check for OTP scams, fake rewards, bank impersonation and malicious links.", label: "Message text", placeholder: "Dear customer your account is blocked. Share OTP...", max: 2000, rows: 5, cta: "Check message" },
};

export default function ScannerPage({ kind, icon }) {
  const cfg = CONFIG[kind];
  const [value, setValue] = useState("");
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [samples, setSamples] = useState([]);
  const out = useRef(null);

  useEffect(() => { setValue(""); setResult(null); setErr(""); api.samples().then((s) => setSamples(s[kind] || [])).catch(() => {}); }, [kind]);

  const submit = async (e) => {
    e?.preventDefault();
    if (!value.trim()) { setErr("Please enter something to analyse."); return; }
    setBusy(true); setErr("");
    try {
      const r = await api.scan(kind, value);
      setResult(r);
      setTimeout(() => out.current?.scrollIntoView({ behavior: "smooth", block: "start" }), 80);
    } catch (e2) { setErr(e2.message); } finally { setBusy(false); }
  };

  return (
    <div>
      <PageHeader title={cfg.title} subtitle={cfg.sub} icon={icon} />
      <form onSubmit={submit} className="card-pad reveal d1">
        <div className="mb-1.5 flex items-center justify-between"><label htmlFor="scan-input" className="label !mb-0">{cfg.label}</label><span className="text-xs text-slate-500 tabular-nums">{value.length}/{cfg.max}</span></div>
        {kind === "url" ? (
          <input id="scan-input" className="input font-mono" value={value} maxLength={cfg.max} onChange={(e) => setValue(e.target.value)} placeholder={cfg.placeholder} autoComplete="off" spellCheck={false} inputMode="url" />
        ) : (
          <textarea id="scan-input" className="input font-mono !text-[13px] leading-6" rows={cfg.rows} value={value} maxLength={cfg.max} onChange={(e) => setValue(e.target.value)} placeholder={cfg.placeholder} spellCheck={false} />
        )}
        <p className="mt-2 flex items-start gap-2 text-xs text-slate-500"><ShieldQuestion size={14} className="mt-0.5 shrink-0" /> Do not paste real passwords or OTPs. If present, sensitive values are masked before anything is saved.</p>
        <div className="mt-4"><ErrorNote>{err}</ErrorNote></div>
        <div className="mt-4 flex flex-wrap items-center gap-3">
          <button className="btn-primary" disabled={busy}>{busy ? <Spinner /> : <ScanSearch size={17} />} {busy ? "Analysing..." : cfg.cta}</button>
          <button type="button" className="btn-ghost" onClick={() => { setValue(""); setResult(null); setErr(""); }}><Eraser size={16} /> Clear</button>
        </div>
        {samples.length > 0 && (
          <div className="mt-6 border-t border-white/[0.06] pt-4">
            <p className="mb-2.5 flex items-center gap-2 text-xs font-medium uppercase tracking-wider text-slate-500"><FlaskConical size={14} /> Sample test cases (demo mode)</p>
            <div className="flex flex-wrap gap-2">
              {samples.map((s) => (
                <button type="button" key={s.id} onClick={() => { setValue(s.text); setResult(null); setErr(""); }} className="chip transition hover:border-cyan-400/40 hover:bg-cyan-400/10 hover:text-cyan-100" title={s.expected === "safe" ? "Expected: safe" : "Expected: suspicious / high risk"}>
                  <span className={`h-1.5 w-1.5 rounded-full ${s.expected === "safe" ? "bg-emerald-400" : "bg-rose-400"}`} /> {s.title}
                </button>
              ))}
            </div>
          </div>
        )}
      </form>
      <div ref={out} className="mt-6 scroll-mt-20">{result && <div className="reveal"><ResultPanel result={result} /></div>}</div>
    </div>
  );
}
