import { useCallback, useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { api } from '../api/client';
import Icon from '../components/Icon';
import ScanResult from '../components/ScanResult';
import { EmptyState, ErrorNote, Modal, PageHeader, Spinner, VerdictBadge } from '../components/ui';
import { fmtDate, typeIcon, typeName } from '../lib/format';

export default function History() {
  const [params, setParams] = useSearchParams();
  const [f, setF] = useState({ type: '', verdict: '', q: '' });
  const [data, setData] = useState(null);
  const [err, setErr] = useState('');
  const [view, setView] = useState(null);
  const [confirm, setConfirm] = useState(false);

  const load = useCallback(() => { api.scans({ ...f, limit: 100 }).then(setData).catch((e) => setErr(e.message)); }, [f]);
  useEffect(() => { const t = setTimeout(load, f.q ? 250 : 0); return () => clearTimeout(t); }, [load, f.q]);

  const open = useCallback(async (id) => { try { setView(await api.getScan(id)); } catch (e) { setErr(e.message); } }, []);
  useEffect(() => { const id = params.get('open'); if (id) { open(id); setParams({}, { replace: true }); } }, [params, open, setParams]);

  const clear = async () => { await api.clearScans(); setConfirm(false); load(); };
  const del = async (id) => { await api.deleteScan(id); load(); };
  const sel = 'input !w-auto';

  return (
    <div>
      <PageHeader title="Scan History" subtitle="Every scan is stored in SQLite (inputs are redacted first). Open a row to view the full report.">
        <button className="btn-danger" disabled={!data?.total} onClick={() => setConfirm(true)}><Icon name="trash" className="h-4 w-4" />Clear history</button>
      </PageHeader>
      <div className="card card-pad mb-4 flex flex-wrap items-center gap-3">
        <div className="relative min-w-[200px] flex-1"><Icon name="search" className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-slate-500" /><input className="input !pl-9" placeholder="Search inputs…" value={f.q} onChange={(e) => setF({ ...f, q: e.target.value })} maxLength={100} aria-label="Search history" /></div>
        <select className={sel} value={f.type} onChange={(e) => setF({ ...f, type: e.target.value })} aria-label="Filter by type"><option value="">All types</option><option value="url">URL</option><option value="email">Email</option><option value="sms">SMS</option></select>
        <select className={sel} value={f.verdict} onChange={(e) => setF({ ...f, verdict: e.target.value })} aria-label="Filter by result"><option value="">All results</option><option>Safe</option><option>Suspicious</option><option>High Risk</option></select>
      </div>
      <ErrorNote>{err}</ErrorNote>
      {!data ? <Spinner /> : data.items.length === 0 ? <EmptyState title="Nothing here" text="No scans match your filters." /> : (
        <div className="card overflow-hidden">
          <div className="overflow-x-auto"><table className="w-full min-w-[640px] text-left text-sm">
            <thead className="border-b border-white/[0.07] text-xs uppercase tracking-wider text-slate-500"><tr><th className="px-4 py-3">Date & time</th><th className="px-4 py-3">Type</th><th className="px-4 py-3">Input</th><th className="px-4 py-3">Result</th><th className="px-4 py-3 text-right">Score</th><th className="px-4 py-3" /></tr></thead>
            <tbody>{data.items.map((s) => (
              <tr key={s.id} className="cursor-pointer border-b border-white/[0.04] transition hover:bg-white/[0.03]" onClick={() => open(s.id)}>
                <td className="whitespace-nowrap px-4 py-3 text-slate-400">{fmtDate(s.created_at)}</td>
                <td className="px-4 py-3"><span className="inline-flex items-center gap-1.5 text-slate-300"><Icon name={typeIcon(s.input_type)} className="h-4 w-4 text-cyan-300" />{typeName(s.input_type)}</span></td>
                <td className="max-w-[280px] truncate px-4 py-3 font-mono text-xs text-slate-400">{s.input_preview}</td>
                <td className="px-4 py-3"><VerdictBadge verdict={s.verdict} /></td>
                <td className="px-4 py-3 text-right font-semibold tabular-nums text-white">{Math.round(s.risk_score)}</td>
                <td className="px-4 py-3 text-right" onClick={(e) => e.stopPropagation()}><button className="p-1.5 text-slate-500 hover:text-red-300" onClick={() => del(s.id)} aria-label={`Delete scan ${s.id}`}><Icon name="trash" className="h-4 w-4" /></button></td>
              </tr>))}</tbody></table></div>
          <div className="border-t border-white/[0.07] px-4 py-2.5 text-xs text-slate-500">Showing {data.items.length} of {data.total}</div>
        </div>)}
      <Modal open={!!view} onClose={() => setView(null)} title={view ? `Report #${view.id}` : ''} wide>{view && <ScanResult scan={view} />}</Modal>
      <Modal open={confirm} onClose={() => setConfirm(false)} title="Clear all scan history?">
        <p className="text-sm text-slate-400">This permanently deletes all your saved scans and reports. This cannot be undone.</p>
        <div className="mt-5 flex justify-end gap-2"><button className="btn-ghost" onClick={() => setConfirm(false)}>Cancel</button><button className="btn-danger" onClick={clear}>Delete everything</button></div>
      </Modal>
    </div>
  );
}
