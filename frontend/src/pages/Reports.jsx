import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../api/client';
import { HBar, Histogram, MatrixBar, Timeline } from '../components/Charts';
import Icon from '../components/Icon';
import { EmptyState, ErrorNote, PageHeader, Spinner, VerdictBadge } from '../components/ui';
import { fmtDate, typeName } from '../lib/format';

const Card = ({ title, note, children, className = '' }) => <div className={`card card-pad ${className}`}><h2 className="font-display text-base text-white">{title}</h2>{note && <p className="mb-3 mt-0.5 text-xs text-slate-500">{note}</p>}<div className={note ? '' : 'mt-3'}>{children}</div></div>;

export default function Reports() {
  const nav = useNavigate();
  const [t, setT] = useState(null);
  const [err, setErr] = useState('');
  useEffect(() => { api.threats().then(setT).catch((e) => setErr(e.message)); }, []);
  if (err) return <ErrorNote>{err}</ErrorNote>;
  if (!t) return <Spinner />;
  if (!t.scans_analysed) return <><PageHeader title="Threat Reports" /><EmptyState title="No data yet" text="Threat statistics appear after your first scans." /></>;

  return (
    <div>
      <PageHeader title="Threat Reports" subtitle={`Threat statistics across your last ${t.scans_analysed} scans.`} />
      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Risk-score distribution" note="How scores spread across all scans."><Histogram hist={t.risk_histogram} /></Card>
        <Card title="Verdicts by scan type" note="Which channel produced the most threats."><MatrixBar matrix={t.matrix} /></Card>
        <Card title="Most common model indicators" note="Indicators that raised risk most often (excludes style features)."><HBar rows={t.top_indicators} color="#22d3ee" /></Card>
        <Card title="Most common social-engineering tactics" note="Rule-based tactic labels found in messages."><HBar rows={t.top_tactics} color="#f87171" /></Card>
        <Card title="30-day activity" className="lg:col-span-2"><Timeline timeline={t.timeline} /></Card>
      </div>
      <Card title="Recent high-risk detections" className="mt-4">
        {t.recent_high_risk.length === 0 ? <p className="text-sm text-slate-400">No high-risk detections - good news.</p> : (
          <ul className="space-y-2">{t.recent_high_risk.map((s) => (
            <li key={s.id} className="flex flex-wrap items-center gap-3 rounded-xl border border-white/[0.06] bg-navy-900/50 p-3">
              <span className="chip">{typeName(s.input_type)}</span><span className="min-w-0 flex-1 truncate font-mono text-xs text-slate-300">{s.input_preview}</span>
              <span className="text-xs text-slate-500">{fmtDate(s.created_at)}</span><VerdictBadge verdict={s.verdict} />
              <button className="btn-ghost !py-1.5" onClick={() => nav(`/history?open=${s.id}`)}>View</button>
              <button className="btn-ghost !py-1.5" onClick={() => api.downloadPdf(s.id)}><Icon name="download" className="h-4 w-4" />PDF</button></li>))}</ul>)}
      </Card>
    </div>
  );
}
