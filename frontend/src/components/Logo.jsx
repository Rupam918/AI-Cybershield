export default function Logo({ size = 30, text = true }) {
  return (
    <span className="inline-flex items-center gap-2.5">
      <svg width={size} height={size} viewBox="0 0 32 32" aria-hidden="true">
        <rect width="32" height="32" rx="8" fill="#0f1720" />
        <path d="M16 6l8 2.8v6.3c0 4.9-3.4 8.4-8 10.4-4.6-2-8-5.5-8-10.4V8.8z" fill="none" stroke="#fff" strokeWidth="1.8" strokeLinejoin="round" />
        <path d="M12.3 15.6l2.8 2.8 5-5.6" fill="none" stroke="#7f84ff" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
      {text && <span className="font-display text-lg font-bold tracking-tight text-ink">CyberShield</span>}
    </span>
  );
}
