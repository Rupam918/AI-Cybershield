import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { api } from '../api/client';
import { TypeBar, Timeline, VerdictDoughnut } from '../components/Charts';
import Icon from '../components/Icon';
import { EmptyState, ErrorNote, PageHeader, Spinner, StatCard, VerdictBadge } from '../components/ui';
import { useAuth } from '../context/AuthContext';
import { fmtDate, typeIcon, typeName } from '../lib/format';

export default function Dashboard() {
  const { user } = useAuth();
  const nav = useNavigate();
  const [d, setD] = useState(null);
  const [err, setErr] = useState('');
  useEffect(() => { api.dashboard().then(setD).catch((e) => setErr(e.message)); }, []);
  if (err) return <ErrorNote>{err}</ErrorNote>;
  if (!d) return <Spinner />;

  return (
    <div>
      <PageHeader title={`Welcome, ${user.name.split(' ')[0]}`} subtitle="Your security overview: what you've scanned and what the AI found.">
        <Link to="/scan/url" className="btn-primary"><Icon name="link" className="h-4 w-4" />Scan a URL</Link>
        <Link to="/scan/sms" className="btn-ghost">Check a message</Link>
      </PageHeader>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Total scans" value={d.total_scans} icon="shield" hint="URLs, emails & SMS" />
        <StatCard label="Safe URLs" value={d.safe_urls} icon="check" tone="green" hint="No strong red flags" />
        <StatCard label="Suspicious URLs" value={d.suspicious_urls} icon="alert" tone="amber" hint="Verify before visiting" />
        <StatCard label="High-risk detections" value={d.high_risk_detections} icon="bolt" tone="red" hint="All scan types" />
      </div>

      {d.total_scans === 0 ? (
        <div className="mt-6"><EmptyState title="No scans yet" text="Run your first scan - or load one of the built-in sample test cases on any scanner page.">
          <Link to="/scan/url" className="btn-primary">Scan a URL</Link><Link to="/scan/email" className="btn-ghost">Analyze an email</Link><Link to="/scan/sms" className="btn-ghost">Check an SMS</Link></EmptyState></div>
      ) : (
        <>
          <div className="mt-6 grid gap-4 lg:grid-cols-3">
            <div className="card card-pad"><h2 className="mb-3 font-display text-base text-white">Threat distribution</h2><VerdictDoughnut data={d.by_verdict} /></div>
            <div className="card card-pad"><h2 className="mb-3 font-display text-base text-white">Scans by type</h2><TypeBar data={d.by_type} /></div>
            <div className="card card-pad"><h2 className="mb-3 font-display text-base text-white">Security statistics</h2>
              <dl className="space-y-3 text-sm">
                {[['Average risk score', `${d.avg_risk_score} / 100`], ['Average confidence', `${d.avg_confidence}%`], ['Threat rate (suspicious + high)', `${d.threat_rate}%`], ['High-risk rate', `${d.high_risk_rate}%`]].map(([k, v]) => <div key={k} className="flex items-center justify-between border-b border-white/[0.06] pb-2"><dt className="text-slate-400">{k}</dt><dd className="font-semibold tabular-nums text-white">{v}</dd></div>)}
              </dl>
              <p className="mt-3 text-xs text-slate-500">Rates are based on your own scans in this demo.</p></div>
          </div>
          <div className="mt-4 grid gap-4 lg:grid-cols-5">
            <div className="card card-pad lg:col-span-3"><h2 className="mb-3 font-display text-base text-white">Scan activity - last 14 days</h2><Timeline timeline={d.timeline} /></div>
            <div className="card card-pad lg:col-span-2"><div className="mb-3 flex items-center justify-between"><h2 className="font-display text-base text-white">Recent activity</h2><Link to="/history" className="text-xs text-cyan-300 hover:underline">View all</Link></div>
              <ul className="space-y-2">{d.recent.map((s) => (
                <li key={s.id}><button onClick={() => nav(`/history?open=${s.id}`)} className="flex w-full items-center gap-3 rounded-xl border border-white/[0.06] bg-navy-900/50 p-2.5 text-left transition hover:border-cyan-400/30">
                  <span className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-white/5 text-cyan-300"><Icon name={typeIcon(s.input_type)} className="h-4 w-4" /></span>
                  <span className="min-w-0 flex-1"><span className="block truncate font-mono text-xs text-slate-300">{s.input_preview}</span><span className="text-[11px] text-slate-500">{typeName(s.input_type)} · {fmtDate(s.created_at)}</span></span>
                  <VerdictBadge verdict={s.verdict} /></button></li>))}</ul></div>
          </div>
        </>
      )}
    </div>
  );
}
