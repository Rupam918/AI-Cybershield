import { Link } from 'react-router-dom';
import Logo from './Logo';

const COLS = [
  ['Check', [['/scan/url', 'A link'], ['/scan/email', 'An email'], ['/scan/sms', 'An SMS or WhatsApp message']]],
  ['Your account', [['/dashboard', 'Dashboard'], ['/history', 'History'], ['/reports', 'Reports']]],
  ['Stay safe', [['/awareness', 'Learn about scams']]],
];

export default function Footer() {
  return (
    <footer className="relative z-10 mt-20 border-t border-ink/[0.08] bg-navy-950/70 backdrop-blur-xl">
      <div className="mx-auto grid max-w-6xl gap-10 px-5 py-12 md:grid-cols-[1.4fr_repeat(3,1fr)]">
        <div>
          <Logo />
          <p className="mt-4 max-w-xs text-sm leading-relaxed text-slate-400">Paste a link, email or message and see whether it is a scam, with the exact words that gave it away. Nothing you paste is ever opened.</p>
        </div>
        {COLS.map(([h, items]) => (
          <div key={h}>
            <h2 className="font-display text-sm font-bold text-ink">{h}</h2>
            <ul className="mt-4 space-y-2.5 text-sm">{items.map(([to, label]) => <li key={to}><Link className="text-slate-400 transition hover:text-cyan-200" to={to}>{label}</Link></li>)}</ul>
          </div>
        ))}
      </div>
      <div className="border-t border-ink/[0.06] px-5 py-5">
        <div className="mx-auto flex max-w-6xl flex-col gap-2 text-xs text-slate-500 sm:flex-row sm:items-center sm:justify-between">
          <p>Lost money to a scam? Call the national cybercrime helpline <b className="text-slate-300">1930</b> or report at cybercrime.gov.in.</p>
          <p>Results are estimates and can be wrong. Always confirm through the official app or website.</p>
        </div>
      </div>
    </footer>
  );
}
