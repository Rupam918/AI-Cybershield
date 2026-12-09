import { useEffect, useState } from 'react';
import { api } from '../api/client';
import Icon from '../components/Icon';
import { ErrorNote, PageHeader, Spinner } from '../components/ui';

function Quiz({ items }) {
  const [ans, setAns] = useState({});
  const score = Object.entries(ans).filter(([i, a]) => items[i].answer === a).length;
  return (
    <div className="card card-pad mt-6">
      <div className="flex items-center justify-between"><h2 className="font-display text-xl text-white">Quick knowledge check</h2><span className="chip">{score}/{items.length} correct</span></div>
      <div className="mt-4 space-y-5">{items.map((q, i) => (
        <div key={i}><p className="text-sm font-medium text-white">{i + 1}. {q.q}</p>
          <div className="mt-2 grid gap-2">{q.options.map((o, k) => {
            const done = ans[i] !== undefined; const right = k === q.answer; const picked = ans[i] === k;
            return <button key={k} disabled={done} onClick={() => setAns({ ...ans, [i]: k })} className={`rounded-xl border px-3.5 py-2 text-left text-sm transition ${done ? (right ? 'border-emerald-400/50 bg-emerald-400/10 text-emerald-200' : picked ? 'border-red-400/50 bg-red-400/10 text-red-200' : 'border-white/[0.06] text-slate-500') : 'border-white/10 bg-white/[0.03] text-slate-300 hover:border-cyan-400/40'}`}>{o}</button>;
          })}</div>
          {ans[i] !== undefined && <p className="mt-2 text-xs text-slate-400">{q.why}</p>}</div>))}</div>
    </div>
  );
}

export default function Awareness() {
  const [d, setD] = useState(null);
  const [err, setErr] = useState('');
  const [open, setOpen] = useState('phishing');
  useEffect(() => { api.awareness().then(setD).catch((e) => setErr(e.message)); }, []);
  if (err) return <ErrorNote>{err}</ErrorNote>;
  if (!d) return <Spinner />;
  return (
    <div>
      <PageHeader title="Cybersecurity Awareness Center" subtitle={d.intro} />
      <div className="grid gap-4 md:grid-cols-2">
        {d.topics.map((t) => {
          const isOpen = open === t.id;
          return (
            <article key={t.id} className={`card card-pad transition ${isOpen ? 'md:col-span-2 !border-cyan-400/30' : ''}`}>
              <button className="flex w-full items-start gap-4 text-left" onClick={() => setOpen(isOpen ? null : t.id)} aria-expanded={isOpen}>
                <span className="grid h-11 w-11 shrink-0 place-items-center rounded-xl bg-cyan-400/10 text-cyan-300"><Icon name={t.icon} className="h-5 w-5" /></span>
                <span className="flex-1"><span className="flex items-center gap-2"><span className="font-display text-lg text-white">{t.title}</span><span className="chip !py-0">{t.level}</span></span><span className="mt-1 block text-sm text-slate-400">{t.summary}</span></span>
                <span className={`mt-1 text-slate-500 transition ${isOpen ? 'rotate-180' : ''}`}>▾</span>
              </button>
              {isOpen && (
                <div className="mt-5 grid gap-5 border-t border-white/[0.07] pt-5 md:grid-cols-2 fade-up">
                  <div><h3 className="mb-2 text-xs font-semibold uppercase tracking-wider text-red-300">Red flags</h3><ul className="space-y-2 text-sm text-slate-300">{t.red_flags.map((x) => <li key={x} className="flex gap-2"><Icon name="alert" className="mt-0.5 h-4 w-4 shrink-0 text-red-300" />{x}</li>)}</ul></div>
                  <div><h3 className="mb-2 text-xs font-semibold uppercase tracking-wider text-emerald-300">What to do</h3><ul className="space-y-2 text-sm text-slate-300">{t.what_to_do.map((x) => <li key={x} className="flex gap-2"><Icon name="check" className="mt-0.5 h-4 w-4 shrink-0 text-emerald-300" />{x}</li>)}</ul></div>
                  <div className="rounded-xl border border-white/[0.07] bg-navy-900/60 p-3.5 text-sm text-slate-300 md:col-span-2"><b className="text-white">Example: </b>{t.example}</div>
                </div>)}
            </article>);
        })}
      </div>
      <Quiz items={d.quiz} />
      <div className="mt-6 rounded-xl border border-cyan-400/20 bg-cyan-400/5 p-4 text-sm text-slate-300"><b className="text-white">Been scammed?</b> Contact your bank immediately, change affected passwords and report it. In India: <span className="text-cyan-200">cybercrime.gov.in</span> or helpline <span className="text-cyan-200">1930</span>.</div>
    </div>
  );
}
