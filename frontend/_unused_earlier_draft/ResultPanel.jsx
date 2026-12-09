import { useState } from "react";
import { CheckCircle2, ChevronsUp, Download, Info, Link2, ShieldAlert, ShieldCheck, ThumbsDown, ThumbsUp, TriangleAlert } from "lucide-react";
import RiskMeter from "./RiskMeter";
import { DemoBanner, ErrorNote, LevelBadge, Spinner } from "./ui";
import { LEVELS, TYPE_LABEL } from "../lib/format";
import { api } from "../lib/api";

const CAT_STYLE = {
  "Urgency / pressure": "bg-amber-400/20 text-amber-100 decoration-amber-300",
  "Credential / OTP request": "bg-rose-400/20 text-rose-100 decoration-rose-300",
  "Threat / consequence": "bg-orange-400/20 text-orange-100 decoration-orange-300",
  "Fake reward / offer": "bg-fuchsia-400/20 text-fuchsia-100 decoration-fuchsia-300",
  "Financial request": "bg-sky-400/20 text-sky-100 decoration-sky-300",
  Impersonation: "bg-violet-400/20 text-violet-100 decoration-violet-300",
  "Suspicious link": "bg-red-500/25 text-red-100 decoration-red-300 font-mono text-[0.85em]",
  "Model-flagged term": "bg-cyan-400/15 text-cyan-100 decoration-cyan-300",
};
const catStyle = (c) => CAT_STYLE[c] || CAT_STYLE["Model-flagged term"];

/** Renders the (already masked) text with model-flagged phrases highlighted. Never uses innerHTML. */
export function HighlightedText({ text, highlights }) {
  const parts = [];
  let cur = 0;
  [...highlights].sort((a, b) => a.start - b.start).forEach((h, i) => {
    if (h.start < cur) return;
    if (h.start > cur) parts.push(<span key={`t${i}`}>{text.slice(cur, h.start)}</span>);
    parts.push(
      <mark key={`h${i}`} title={`${h.category} (weight ${h.weight})`} className={`rounded px-0.5 underline decoration-dotted underline-offset-4 ${catStyle(h.category)}`}>
        {text.slice(h.start, h.end)}
      </mark>,
    );
    cur = h.end;
  });
  parts.push(<span key="end">{text.slice(cur)}</span>);
  return <div className="max-h-80 overflow-auto whitespace-pre-wrap break-words rounded-xl border border-white/[0.07] bg-ink-900/80 p-4 text-sm leading-7 text-slate-200">{parts}</div>;
}

function Indicator({ i, max }) {
  const up = i.impact === "increases", down = i.impact === "decreases";
  const color = up ? "#fb7185" : down ? "#34d399" : "#67e8f9";
  const pct = Math.max(6, Math.min(100, (Math.abs(i.weight) / (max || 1)) * 100));
  return (
    <li className="rounded-xl border border-white/[0.06] bg-white/[0.02] p-3.5">
      <div className="flex items-start gap-3">
        <span className="mt-0.5" style={{ color }}>{up ? <TriangleAlert size={17} /> : down ? <CheckCircle2 size={17} /> : <Info size={17} />}</span>
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
            <span className="font-medium text-slate-100 break-words">{i.title}</span>
            {i.category && <span className="chip !py-0 text-[10px]">{i.category}</span>}
          </div>
          <p className="mt-0.5 text-[13px] leading-relaxed text-slate-400 break-words">{i.detail}</p>
          {i.weight !== 0 && (
            <div className="mt-2 flex items-center gap-2" title="Contribution to the model's log-odds (larger = stronger influence)">
              <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-white/[0.06]"><div className="h-full rounded-full transition-all duration-700" style={{ width: `${pct}%`, background: color }} /></div>
              <span className="w-12 text-right font-mono text-[11px] text-slate-500">{i.weight > 0 ? "+" : ""}{i.weight}</span>
            </div>
          )}
        </div>
      </div>
    </li>
  );
}

function Feedback({ scanId }) {
  const [verdict, setVerdict] = useState(null);
  const [comment, setComment] = useState("");
  const [state, setState] = useState("idle");
  const [err, setErr] = useState("");
  const send = async () => {
    setState("sending"); setErr("");
    try { await api.feedback({ scan_id: scanId, verdict, comment }); setState("done"); }
    catch (e) { setErr(e.message); setState("idle"); }
  };
  if (state === "done") return <p className="flex items-center gap-2 text-sm text-emerald-300"><CheckCircle2 size={16} /> Thanks - your feedback helps evaluate the model.</p>;
  const opts = [["correct", "Result is correct", ThumbsUp], ["false_positive", "False alarm (it is safe)", ThumbsDown], ["false_negative", "Missed a threat", ShieldAlert]];
  return (
    <div className="space-y-3">
      <div className="flex flex-wrap gap-2">
        {opts.map(([v, text, Icon]) => (
          <button key={v} onClick={() => setVerdict(v)} className={`btn !px-3 !py-2 border text-xs ${verdict === v ? "border-cyan-400/60 bg-cyan-400/15 text-cyan-200" : "border-white/10 bg-white/[0.03] text-slate-300 hover:bg-white/[0.07]"}`}>
            <Icon size={14} /> {text}
          </button>
        ))}
      </div>
      {verdict && (
        <>
          <textarea className="input" rows={2} maxLength={500} placeholder="Optional comment (max 500 characters). Do not include passwords or OTPs." value={comment} onChange={(e) => setComment(e.target.value)} />
          <ErrorNote>{err}</ErrorNote>
          <button className="btn-primary !py-2" onClick={send} disabled={state === "sending"}>{state === "sending" ? <Spinner /> : "Send feedback"}</button>
        </>
      )}
    </div>
  );
}

export default function ResultPanel({ result, compact = false }) {
  const [pdfBusy, setPdfBusy] = useState(false);
  const [pdfErr, setPdfErr] = useState("");
  if (!result) return null;
  const lvl = LEVELS[result.label];
  const isText = result.input_type !== "url";
  const raise = result.indicators.filter((i) => i.impact === "increases");
  const lower = result.indicators.filter((i) => i.impact === "decreases");
  const info = result.indicators.filter((i) => i.impact === "info");
  const max = Math.max(...result.indicators.map((i) => Math.abs(i.weight)), 1);
  const Icon = result.label === "Safe" ? ShieldCheck : ShieldAlert;

  const pdf = async () => {
    setPdfBusy(true); setPdfErr("");
    try { await api.downloadPdf(result.id); } catch (e) { setPdfErr(e.message); } finally { setPdfBusy(false); }
  };

  return (
    <div className="space-y-5">
      {/* verdict */}
      <section className={`card relative overflow-hidden border ${lvl.border}`} aria-live="polite">
        <div className="pointer-events-none absolute -right-24 -top-24 h-64 w-64 rounded-full opacity-20 blur-3xl" style={{ background: lvl.hex }} />
        <div className="relative grid gap-6 p-5 sm:p-7 md:grid-cols-[280px,1fr] md:items-center">
          <RiskMeter score={result.risk_score} label={result.label} />
          <div>
            <div className="flex flex-wrap items-center gap-2.5">
              <LevelBadge label={result.label} className="!text-sm !px-3 !py-1.5" />
              <span className="chip">{TYPE_LABEL[result.input_type]} scan{result.id ? ` #${result.id}` : ""}</span>
            </div>
            <h2 className="mt-3 flex items-start gap-2.5 font-display text-xl text-white sm:text-2xl"><Icon className="mt-1 shrink-0" size={24} style={{ color: lvl.hex }} /> <span>{result.summary}</span></h2>
            <div className="mt-5 max-w-md">
              <div className="mb-1.5 flex items-center justify-between text-xs">
                <span className="font-medium uppercase tracking-wider text-slate-400" title="How decisive the model is. Separate from the risk score, and lowered for unfamiliar input.">Detection confidence</span>
                <span className="font-mono text-slate-200">{result.confidence}%</span>
              </div>
              <div className="h-2 overflow-hidden rounded-full bg-white/[0.07]"><div className="h-full rounded-full bg-gradient-to-r from-cyan-400 to-blue-500 transition-all duration-1000" style={{ width: `${result.confidence}%` }} /></div>
              <p className="mt-2 text-xs text-slate-500">Risk score = estimated probability of phishing / scam. Confidence = how decisive the model is - they are different measures.</p>
            </div>
            {result.id && !compact && (
              <div className="no-print mt-5 flex flex-wrap items-center gap-3">
                <button className="btn-ghost" onClick={pdf} disabled={pdfBusy}>{pdfBusy ? <Spinner /> : <Download size={16} />} Download PDF report</button>
                {pdfErr && <span className="text-xs text-rose-300">{pdfErr}</span>}
              </div>
            )}
          </div>
        </div>
      </section>

      <DemoBanner text={result.model?.demo_mode ? result.model.disclaimer : undefined} />

      {/* analysed content */}
      <section className="card-pad">
        <h3 className="mb-3 flex items-center gap-2 font-display text-base text-white"><Link2 size={17} className="text-cyan-300" /> {isText ? "Highlighted suspicious phrases" : "Analysed URL"}</h3>
        {isText ? (
          <>
            <HighlightedText text={result.analyzed_text} highlights={result.highlights} />
            {result.highlights.length === 0 && <p className="mt-2 text-sm text-slate-400">No phrases stood out to the model.</p>}
            {Object.keys(result.categories || {}).length > 0 && (
              <div className="mt-4">
                <p className="mb-2 text-xs uppercase tracking-wider text-slate-500">Pattern annotations (lexicon labels - they do not change the score)</p>
                <div className="flex flex-wrap gap-2">{Object.entries(result.categories).map(([c, n]) => <span key={c} className={`chip ${catStyle(c)} !border-transparent`}>{c} <b>×{n}</b></span>)}</div>
              </div>
            )}
          </>
        ) : (
          <code className="block break-all rounded-xl border border-white/[0.07] bg-ink-900/80 p-4 font-mono text-sm text-cyan-200">{result.normalized_input}</code>
        )}
        {result.redactions > 0 && <p className="mt-3 flex items-center gap-2 text-xs text-amber-300"><ShieldCheck size={14} /> {result.redactions} sensitive value(s) (OTP / password / card) were masked and are never stored.</p>}
      </section>

      {/* explainability */}
      <section className="card-pad">
        <h3 className="mb-1 flex items-center gap-2 font-display text-base text-white"><ChevronsUp size={18} className="text-cyan-300" /> Why this score? (explainable AI)</h3>
        <p className="mb-4 text-sm text-slate-400">Each bar is the real contribution of a feature to the model's decision (coefficient × feature value of the logistic-regression model).</p>
        <div className="grid gap-5 lg:grid-cols-2">
          <div>
            <h4 className="mb-2 text-xs font-medium uppercase tracking-wider text-rose-300">Raises risk ({raise.length})</h4>
            <ul className="space-y-2.5">{raise.length ? raise.map((i) => <Indicator key={i.id + i.title} i={i} max={max} />) : <li className="text-sm text-slate-500">No risk-increasing indicators.</li>}</ul>
          </div>
          <div>
            <h4 className="mb-2 text-xs font-medium uppercase tracking-wider text-emerald-300">Lowers risk / context ({lower.length + info.length})</h4>
            <ul className="space-y-2.5">{[...lower, ...info].length ? [...lower, ...info].map((i) => <Indicator key={i.id + i.title} i={i} max={max} />) : <li className="text-sm text-slate-500">No reassuring indicators.</li>}</ul>
          </div>
        </div>
      </section>

      {/* links */}
      {result.links?.length > 0 && (
        <section className="card-pad">
          <h3 className="mb-3 font-display text-base text-white">Links & sender found <span className="text-xs font-normal text-slate-500">(analysed by the URL model, never opened)</span></h3>
          <div className="overflow-x-auto"><table className="w-full min-w-[420px]"><thead><tr><th className="th">Address</th><th className="th">Score</th><th className="th">Rating</th></tr></thead>
            <tbody className="divide-y divide-white/[0.05]">{result.links.map((l, i) => (
              <tr key={i}><td className="td max-w-[320px] break-all font-mono text-xs text-slate-300">{l.role === "sender" && <span className="chip mr-2 !py-0 text-[10px]">sender</span>}{l.url}</td><td className="td font-mono">{l.risk_score}</td><td className="td"><LevelBadge label={l.label} /></td></tr>
            ))}</tbody></table></div>
        </section>
      )}

      <div className="grid gap-5 lg:grid-cols-2">
        <section className="card-pad">
          <h3 className="mb-3 font-display text-base text-white">Recommended actions</h3>
          <ul className="space-y-2 text-sm text-slate-300">{result.recommendations.map((r, i) => <li key={i} className="flex gap-2.5"><CheckCircle2 size={16} className="mt-0.5 shrink-0 text-cyan-300" />{r}</li>)}</ul>
        </section>
        <section className="card-pad">
          <h3 className="mb-3 font-display text-base text-white">Safety notes & limitations</h3>
          <ul className="space-y-2 text-sm text-slate-400">
            {result.notes.map((n, i) => <li key={i} className="flex gap-2.5"><Info size={16} className="mt-0.5 shrink-0 text-slate-500" />{n}</li>)}
            <li className="flex gap-2.5"><Info size={16} className="mt-0.5 shrink-0 text-slate-500" />AI can produce false positives and false negatives. Treat this as decision support, not proof.</li>
          </ul>
        </section>
      </div>

      {result.id && !compact && (
        <section className="card-pad no-print">
          <h3 className="mb-3 font-display text-base text-white">Was this result helpful?</h3>
          <Feedback scanId={result.id} />
        </section>
      )}
    </div>
  );
}
