export default function Logo({ size = 34, text = true }) {
  return (
    <span className="inline-flex items-center gap-2.5">
      <svg width={size} height={size} viewBox="0 0 32 32" aria-hidden="true">
        <defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#22d3ee" /><stop offset="1" stopColor="#3b82f6" /></linearGradient></defs>
        <path d="M16 2l12 4v9c0 7-5 12.5-12 15C9 27.5 4 22 4 15V6z" fill="url(#lg)" />
        <path d="M10.5 16l4 4 7-8" fill="none" stroke="#050a18" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
      {text && <span className="font-display text-lg font-semibold tracking-tight text-white">AI Cyber<span className="text-cyan-400">Shield</span></span>}
    </span>
  );
}
