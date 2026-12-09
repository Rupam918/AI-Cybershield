import { useState } from 'react';
import { api } from '../api/client';
import { fmtDate, typeName, verdictStyle } from '../lib/format';
import FeedbackBox from './FeedbackBox';
import HighlightedText from './HighlightedText';
import Icon from './Icon';
import RiskMeter from './RiskMeter';
import { DemoNotice, VerdictBadge } from './ui';

const SEV = { high: 'border-red-400/30 bg-red-400/10 text-red-200', medium: 'border-amber-400/30 bg-amber-400/10 text-amber-200', low: 'border-slate-400/20 bg-white/5 text-slate-300', info: 'border-cyan-400/30 bg-cyan-400/10 text-cyan-200' };

function Section({ title, icon, children }) {
  return <section className="card card-pad fade-up"><h3 className="mb-4 flex items-center gap-2 font-display text-base text-white"><Icon name={icon} className="h-4 w-4 text-cyan-300" />{title}</h3>{children}</section>;
}

/** Full explainable report for one scan. `scan` = { id, created_at, input_preview, report }. */
export default function ScanResult({ scan, showFeedback = true }) {
  const r = scan.report;
  const [pdfBusy, setPdfBusy] = useState(false);
  const maxImpact = Math.max(1, ...r.indicators.map((i) => Math.abs(i.impact)));
  const s = verdictStyle(r.verdict);
  const download = async () => { setPdfBusy(true); try { await api.downloadPdf(scan.id); } finally { setPdfBusy(false); } };
  const msg = {
    'High Risk': 'Strong phishing / scam indicators. Do not interact.',
    Suspicious: 'Some red flags. Verify independently before acting.',
    Safe: 'No strong red flags found - still stay cautious.',
  }[r.verdict];

  return (
    <div className="space-y-5">
      <div className="card card-pad fade-up" style={{ boxShadow: `0 0 60px -30px ${s.hex}` }}>
        <div className="grid items-center gap-6 md:grid-cols-[minmax(0,300px)_1fr]">
          <RiskMeter score={r.risk_score} verdict={r.verdict} />
          <div>
            <div className="flex flex-wrap items-center gap-2"><VerdictBadge verdict={r.verdict} className="!text-sm" /><span className="chip">{typeName(r.input_type)} scan · #{scan.id}</span><span className="text-xs text-slate-500">{fmtDate(scan.created_at)}</span></div>
            <p className="mt-3 font-display text-xl text-white">{msg}</p>
            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <div>
                <div className="flex justify-between text-xs text-slate-400"><span>Phishing probability</span><span className="tabular-nums text-slate-200">{(r.phishing_probability * 100).toFixed(1)}%</span></div>
                <div className="mt-1.5 h-2 overflow-hidden rounded-full bg-white/10"><div className="h-full rounded-full transition-all duration-1000" style={{ width: `${r.phishing_probability * 100}%`, background: s.hex }} /></div>
              </div>
              <div>
                <div className="flex justify-between text-xs text-slate-400"><span>Detection confidence</span><span className="tabular-nums text-slate-200">{r.confidence.toFixed(1)}%</span></div>
                <div className="mt-1.5 h-2 overflow-hidden rounded-full bg-white/10"><div className="h-full rounded-full bg-gradient-to-r from-cyan-400 to-blue-500 transition-all duration-1000" style={{ width: `${r.confidence}%` }} /></div>
              </div>
            </div>
            <p className="mt-3 text-xs leading-relaxed text-slate-500">Risk score = how likely the input is malicious. Confidence = how certain the model is about that prediction (separate measure; lower for unfamiliar text).</p>
            <div className="mt-4 flex flex-wrap gap-2"><button className="btn-primary" onClick={download} disabled={pdfBusy}><Icon name="download" className="h-4 w-4" />{pdfBusy ? 'Preparing…' : 'Download PDF report'}</button></div>
          </div>
        </div>
        <div className="mt-5"><DemoNotice model={r.model} /></div>
      </div>

      <Section title={r.input_type === 'url' ? 'Analysed URL (defanged - never opened)' : 'Message with highlighted phrases'} icon={r.input_type === 'url' ? 'link' : 'eye'}>
        {r.input_type === 'url'
          ? <div className="break-all rounded-xl border border-white/[0.07] bg-navy-900/80 p-4 font-mono text-[13px] text-slate-200">{r.defanged}</div>
          : <HighlightedText text={scan.input_preview} highlights={r.highlights} flags={r.rule_flags} />}
        {r.redactions > 0 && <p className="mt-3 flex items-center gap-2 text-xs text-amber-200"><Icon name="lock" className="h-3.5 w-3.5" />{r.redactions} sensitive value(s) (OTP / card / password) were redacted before analysis and storage.</p>}
        {r.details?.vocabulary_coverage !== undefined && r.details.vocabulary_coverage < 0.4 && <p className="mt-3 text-xs text-amber-200">Much of this text is unfamiliar to the model, so confidence is reduced.</p>}
      </Section>

      <Section title="Why this result? Key indicators from the AI model" icon="cpu">
        {r.indicators.length === 0 ? <p className="text-sm text-slate-400">No individual feature had a strong influence.</p> : (
          <ul className="space-y-3">
            {r.indicators.map((i) => (
              <li key={i.name} className="rounded-xl border border-white/[0.06] bg-navy-900/50 p-3.5">
                <div className="flex items-center justify-between gap-3">
                  <span className="text-sm font-medium text-white">{i.label}</span>
                  <span className={`shrink-0 rounded-full px-2 py-0.5 text-xs font-semibold tabular-nums ${i.direction === 'increase' ? 'bg-red-400/15 text-red-300' : 'bg-emerald-400/15 text-emerald-300'}`}>{i.direction === 'increase' ? '▲ raises risk' : '▼ lowers risk'} {i.impact > 0 ? '+' : ''}{i.impact}</span>
                </div>
                <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-white/10"><div className="h-full rounded-full" style={{ width: `${(Math.abs(i.impact) / maxImpact) * 100}%`, background: i.direction === 'increase' ? '#f87171' : '#34d399' }} /></div>
                <p className="mt-2 text-xs leading-relaxed text-slate-400">{i.description}</p>
              </li>
            ))}
          </ul>
        )}
        <p className="mt-3 text-xs text-slate-500">Impact unit: {r.impact_unit}. {r.input_type === 'url' ? 'Measured by replacing each feature with its typical legitimate value and observing the change in predicted risk.' : 'Exact contribution of each phrase/feature to the linear model’s decision.'}</p>
      </Section>

      {r.rule_flags.length > 0 && (
        <Section title={r.input_type === 'url' ? 'Heuristic checks' : 'Detected social-engineering tactics'} icon="alert">
          <div className="grid gap-3 sm:grid-cols-2">
            {r.rule_flags.map((f, k) => (
              <div key={k} className={`rounded-xl border p-3.5 ${SEV[f.severity] || SEV.low}`}>
                <div className="flex items-center justify-between text-sm font-semibold"><span>{f.label}</span><span className="text-[10px] uppercase tracking-wider opacity-80">{f.severity}</span></div>
                {f.matches?.length > 0 && <div className="mt-1.5 flex flex-wrap gap-1">{f.matches.map((m) => <code key={m} className="rounded bg-black/30 px-1.5 py-0.5 text-[11px]">{m}</code>)}</div>}
                <p className="mt-2 text-xs opacity-80">{f.why}</p>
              </div>
            ))}
          </div>
          <p className="mt-3 text-xs text-slate-500">These rule-based labels explain tactics in plain language. The risk score itself comes from the trained model.</p>
        </Section>
      )}

      {r.links?.length > 0 && (
        <Section title="Links found (each analysed with the URL model, never opened)" icon="link">
          <ul className="space-y-2">{r.links.map((l, k) => <li key={k} className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-white/[0.06] bg-navy-900/50 p-3"><code className="break-all text-xs text-slate-200">{l.defanged}</code><span className="flex items-center gap-2"><span className="text-xs tabular-nums text-slate-400">{l.risk_score}/100</span><VerdictBadge verdict={l.verdict} /></span></li>)}</ul>
        </Section>
      )}

      <Section title="Recommended actions" icon="shield">
        <ul className="space-y-2.5">{r.recommendations.map((t, k) => <li key={k} className="flex gap-2.5 text-sm text-slate-300"><Icon name="check" className="mt-0.5 h-4 w-4 shrink-0 text-cyan-300" />{t}</li>)}</ul>
      </Section>

      <div className="rounded-xl border border-white/[0.07] bg-white/[0.02] p-4 text-xs leading-relaxed text-slate-400"><b className="text-slate-300">Limitations & false-positive risk.</b> {r.limitations}</div>
      {showFeedback && <FeedbackBox scanId={scan.id} />}
    </div>
  );
}
