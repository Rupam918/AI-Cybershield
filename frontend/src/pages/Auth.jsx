import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import Logo from '../components/Logo';
import { ErrorNote } from '../components/ui';
import { useAuth } from '../context/AuthContext';

export default function Auth({ mode }) {
  const isReg = mode === 'register';
  const { login, register, demo } = useAuth();
  const nav = useNavigate();
  const loc = useLocation();
  const [f, setF] = useState({ name: '', email: '', password: '' });
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const go = () => nav(loc.state?.from || '/dashboard', { replace: true });

  const pwOk = { len: f.password.length >= 8, up: /[A-Z]/.test(f.password), low: /[a-z]/.test(f.password), dig: /\d/.test(f.password) };
  const submit = async (e) => {
    e.preventDefault(); setErr('');
    if (isReg && !Object.values(pwOk).every(Boolean)) return setErr('Password needs 8+ characters with upper-case, lower-case and a digit.');
    setBusy(true);
    try { isReg ? await register(f.name, f.email, f.password) : await login(f.email, f.password); go(); }
    catch (ex) { setErr(ex.message); } finally { setBusy(false); }
  };
  const tryDemo = async () => { setBusy(true); try { await demo(); go(); } catch (ex) { setErr(ex.message); setBusy(false); } };

  return (
    <div className="relative grid min-h-screen place-items-center overflow-hidden px-4 py-10">
      <div className="grid-bg pointer-events-none absolute inset-0 [mask-image:radial-gradient(ellipse_at_center,black,transparent_70%)]" />
      <div className="relative w-full max-w-md fade-up">
        <Link to="/" className="mb-6 flex justify-center"><Logo size={38} /></Link>
        <form onSubmit={submit} className="card card-pad space-y-4">
          <div><h1 className="h-display text-2xl">{isReg ? 'Create your account' : 'Welcome back'}</h1><p className="mt-1 text-sm text-slate-400">{isReg ? 'Passwords are stored as bcrypt hashes.' : 'Sign in to your security dashboard.'}</p></div>
          {isReg && <div><label className="label" htmlFor="name">Name</label><input id="name" className="input" required minLength={2} maxLength={60} value={f.name} onChange={set('name')} autoComplete="name" /></div>}
          <div><label className="label" htmlFor="email">Email</label><input id="email" type="email" className="input" required value={f.email} onChange={set('email')} autoComplete="email" /></div>
          <div><label className="label" htmlFor="pw">Password</label><input id="pw" type="password" className="input" required maxLength={72} value={f.password} onChange={set('password')} autoComplete={isReg ? 'new-password' : 'current-password'} />
            {isReg && <ul className="mt-2 grid grid-cols-2 gap-1 text-xs">{[['len', '8+ characters'], ['up', 'Upper-case'], ['low', 'Lower-case'], ['dig', 'Number']].map(([k, t]) => <li key={k} className={pwOk[k] ? 'text-emerald-300' : 'text-slate-500'}>{pwOk[k] ? '✓' : '○'} {t}</li>)}</ul>}
          </div>
          <ErrorNote>{err}</ErrorNote>
          <button className="btn-primary w-full" disabled={busy}>{busy ? 'Please wait…' : isReg ? 'Create account' : 'Sign in'}</button>
          <div className="flex items-center gap-3 text-xs text-slate-600"><span className="h-px flex-1 bg-white/10" />or<span className="h-px flex-1 bg-white/10" /></div>
          <button type="button" className="btn-ghost w-full" onClick={tryDemo} disabled={busy}>Continue with demo account</button>
          <p className="text-center text-sm text-slate-400">{isReg ? <>Already registered? <Link className="text-cyan-300 hover:underline" to="/login">Sign in</Link></> : <>New here? <Link className="text-cyan-300 hover:underline" to="/register">Create an account</Link></>}</p>
          <p className="text-center text-[11px] text-slate-600">Use a throw-away password - do not reuse a real banking password in a demo project.</p>
        </form>
      </div>
    </div>
  );
}
