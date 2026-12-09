import { useEffect, useState } from 'react';
import { api } from '../api/client';
import { TypeBar, Trend, VerdictDoughnut } from '../components/Charts';
import { ErrorNote, Modal, PageHeader, Spinner, StatCard } from '../components/ui';
import { fmtDate } from '../lib/format';

export default function Admin() {
  const [o, setO] = useState(null), [users, setUsers] = useState([]), [fb, setFb] = useState([]);
  const [err, setErr] = useState(''), [busy, setBusy] = useState(false), [confirm, setConfirm] = useState(false), [msg, setMsg] = useState('');
  const load = () => Promise.all([api.adminOverview(), api.adminUsers(), api.adminFeedback()]).then(([a, b, c]) => { setO(a); setUsers(b); setFb(c); }).catch((e) => setErr(e.message));
  useEffect(() => { load(); }, []);
  const retrain = async () => { setConfirm(false); setBusy(true); setMsg(''); try { await api.adminRetrain(); setMsg('Models retrained successfully.'); await load(); } catch (e) { setErr(e.message); } finally { setBusy(false); } };
  if (err && !o) return <ErrorNote>{err}</ErrorNote>;
  if (!o) return <Spinner />;
  const th = 'px-4 py-2.5 text-xs uppercase tracking-wider text-slate-500';
  return (
    <div>
      <PageHeader title="Admin Dashboard" subtitle="Platform-wide overview. Visible to administrators only.">
        <button className="btn-ghost" onClick={() => setConfirm(true)} disabled={busy}>{busy ? 'Retraining… (~1 min)' : 'Retrain models'}</button>
      </PageHeader>
      <ErrorNote>{err}</ErrorNote>{msg && <div className="mb-4 rounded-xl border border-emerald-400/30 bg-emerald-400/10 p-3 text-sm text-emerald-200">{msg}</div>}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Users" value={o.users} icon="users" /><StatCard label="Total scans" value={o.scans} icon="shield" tone="blue" />
        <StatCard label="Feedback" value={o.feedback_count} icon="star" tone="amber" hint={`avg rating ${o.avg_rating}`} />
        <StatCard label="User agreement" value={o.user_agreement_rate == null ? '—' : `${o.user_agreement_rate}%`} icon="check" tone="green" hint="said the result was correct" />
      </div>
      <div className="mt-4 grid gap-4 lg:grid-cols-3">
        <div className="card card-pad"><h2 className="mb-3 font-display text-base text-white">Verdicts</h2><VerdictDoughnut data={o.by_verdict} /></div>
        <div className="card card-pad"><h2 className="mb-3 font-display text-base text-white">By type</h2><TypeBar data={o.by_type} /></div>
        <div className="card card-pad"><h2 className="mb-3 font-display text-base text-white">Daily scans</h2><Trend labels={o.daily.map((d) => d.d.slice(5))} values={o.daily.map((d) => d.n)} /></div>
      </div>
      <div className="card mt-4 overflow-x-auto"><h2 className="p-5 pb-2 font-display text-base text-white">Users</h2><table className="w-full min-w-[560px] text-left text-sm"><thead><tr><th className={th}>Name</th><th className={th}>Email</th><th className={th}>Role</th><th className={th}>Scans</th><th className={th}>Joined</th></tr></thead>
        <tbody>{users.map((u) => <tr key={u.id} className="border-t border-white/[0.05]"><td className="px-4 py-2.5 text-white">{u.name}</td><td className="px-4 py-2.5 text-slate-400">{u.email}</td><td className="px-4 py-2.5"><span className="chip capitalize">{u.is_demo ? 'demo' : u.role}</span></td><td className="px-4 py-2.5 tabular-nums">{u.scans}</td><td className="px-4 py-2.5 text-slate-500">{fmtDate(u.created_at)}</td></tr>)}</tbody></table></div>
      <div className="card mt-4 p-5"><h2 className="mb-3 font-display text-base text-white">User feedback</h2>
        {fb.length === 0 ? <p className="text-sm text-slate-400">No feedback yet.</p> : <ul className="space-y-2">{fb.map((f) => <li key={f.id} className="rounded-xl border border-white/[0.06] bg-navy-900/50 p-3 text-sm"><div className="flex flex-wrap items-center gap-2 text-xs text-slate-500"><span>{f.email}</span><span>· scan #{f.scan_id ?? '—'}</span><span>· {fmtDate(f.created_at)}</span>{f.rating && <span className="text-amber-300">{'★'.repeat(f.rating)}</span>}{f.was_correct !== null && <span className={f.was_correct ? 'text-emerald-300' : 'text-red-300'}>{f.was_correct ? 'marked correct' : 'marked wrong'}</span>}</div>{f.comment && <p className="mt-1 text-slate-300">{f.comment}</p>}</li>)}</ul>}</div>
      <Modal open={confirm} onClose={() => setConfirm(false)} title="Retrain all models?"><p className="text-sm text-slate-400">Runs <code>python -m ml.train</code> on the CSV datasets in <code>ml/data</code> and replaces the current models. Takes about a minute.</p><div className="mt-5 flex justify-end gap-2"><button className="btn-ghost" onClick={() => setConfirm(false)}>Cancel</button><button className="btn-primary" onClick={retrain}>Retrain</button></div></Modal>
    </div>
  );
}
