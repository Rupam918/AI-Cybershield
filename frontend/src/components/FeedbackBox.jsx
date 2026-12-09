import { useState } from 'react';
import { api } from '../api/client';
import Icon from './Icon';

export default function FeedbackBox({ scanId }) {
  const [rating, setRating] = useState(0);
  const [ok, setOk] = useState(null);
  const [comment, setComment] = useState('');
  const [state, setState] = useState('idle');
  const [err, setErr] = useState('');
  const submit = async () => {
    setState('sending'); setErr('');
    try { await api.feedback({ scan_id: scanId, rating: rating || null, was_correct: ok, comment: comment || null }); setState('done'); }
    catch (e) { setErr(e.message); setState('idle'); }
  };
  if (state === 'done') return <div className="rounded-xl border border-emerald-400/30 bg-emerald-400/10 p-4 text-sm text-emerald-200">Thank you! Your feedback helps us measure false positives and false negatives.</div>;
  return (
    <div className="rounded-xl border border-white/[0.07] bg-navy-900/60 p-4">
      <div className="mb-3 text-sm font-medium text-white">Was this result helpful?</div>
      <div className="flex flex-wrap items-center gap-4">
        <div className="flex gap-2">
          <button className={`btn-ghost !py-1.5 ${ok === true ? '!border-emerald-400/60 !text-emerald-300' : ''}`} onClick={() => setOk(true)}>Correct</button>
          <button className={`btn-ghost !py-1.5 ${ok === false ? '!border-red-400/60 !text-red-300' : ''}`} onClick={() => setOk(false)}>Wrong</button>
        </div>
        <div className="flex" role="radiogroup" aria-label="Rating">{[1, 2, 3, 4, 5].map((n) => <button key={n} onClick={() => setRating(n)} aria-label={`${n} stars`} className={`p-0.5 ${n <= rating ? 'text-amber-300' : 'text-slate-600 hover:text-slate-400'}`}><Icon name="star" fill={n <= rating} className="h-5 w-5" /></button>)}</div>
      </div>
      <textarea className="input mt-3 h-20 resize-none" maxLength={1000} placeholder="Optional comment (don't include passwords or OTPs)" value={comment} onChange={(e) => setComment(e.target.value)} />
      {err && <div className="mt-2 text-xs text-red-300">{err}</div>}
      <button className="btn-primary mt-3" disabled={state === 'sending' || (ok === null && !rating && !comment)} onClick={submit}>Send feedback</button>
    </div>
  );
}
