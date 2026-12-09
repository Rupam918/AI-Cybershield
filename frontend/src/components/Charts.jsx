import { Bar, Doughnut, Line } from 'react-chartjs-2';
import { TYPE_COLORS, TYPE_LABEL, VERDICTS, VERDICT_COLORS } from '../lib/chart';

const grid = { grid: { color: 'rgba(148,163,184,0.08)' }, border: { display: false } };
const noGrid = { grid: { display: false }, border: { display: false } };
const base = { responsive: true, maintainAspectRatio: false };

export function VerdictDoughnut({ data }) {
  const total = VERDICTS.reduce((a, v) => a + (data[v] || 0), 0);
  return (
    <div className="relative h-60">
      <Doughnut data={{ labels: VERDICTS, datasets: [{ data: VERDICTS.map((v) => data[v] || 0), backgroundColor: VERDICTS.map((v) => VERDICT_COLORS[v]), borderColor: '#0a1329', borderWidth: 3, hoverOffset: 6 }] }}
        options={{ ...base, cutout: '68%', plugins: { legend: { position: 'bottom' } } }} />
      <div className="pointer-events-none absolute inset-x-0 top-[40%] text-center"><div className="font-display text-3xl text-white">{total}</div><div className="text-[11px] uppercase tracking-widest text-slate-500">scans</div></div>
    </div>
  );
}

export function TypeBar({ data }) {
  const keys = ['url', 'email', 'sms'];
  return <div className="h-60"><Bar data={{ labels: keys.map((k) => TYPE_LABEL[k]), datasets: [{ data: keys.map((k) => data[k] || 0), backgroundColor: keys.map((k) => TYPE_COLORS[k]), borderRadius: 8, maxBarThickness: 56 }] }}
    options={{ ...base, plugins: { legend: { display: false } }, scales: { x: noGrid, y: { ...grid, beginAtZero: true, ticks: { precision: 0 } } } }} /></div>;
}

export function Timeline({ timeline, stacked = true }) {
  const labels = timeline.labels.map((d) => d.slice(5));
  return <div className="h-64"><Bar data={{ labels, datasets: VERDICTS.map((v) => ({ label: v, data: timeline.series[v], backgroundColor: VERDICT_COLORS[v], borderRadius: 4, maxBarThickness: 22 })) }}
    options={{ ...base, interaction: { mode: 'index', intersect: false }, plugins: { legend: { position: 'bottom' } }, scales: { x: { ...noGrid, stacked }, y: { ...grid, stacked, beginAtZero: true, ticks: { precision: 0 } } } }} /></div>;
}

export function HBar({ rows, color = '#22d3ee' }) {
  return <div style={{ height: Math.max(180, rows.length * 38) }}><Bar data={{ labels: rows.map((r) => r[0]), datasets: [{ data: rows.map((r) => r[1]), backgroundColor: color, borderRadius: 6, maxBarThickness: 20 }] }}
    options={{ ...base, indexAxis: 'y', plugins: { legend: { display: false } }, scales: { x: { ...grid, beginAtZero: true, ticks: { precision: 0 } }, y: noGrid } }} /></div>;
}

export function Histogram({ hist }) {
  const colors = ['#34d399', '#34d399', '#fbbf24', '#f87171', '#f87171'];
  return <div className="h-60"><Bar data={{ labels: hist.labels, datasets: [{ data: hist.counts, backgroundColor: colors, borderRadius: 8 }] }}
    options={{ ...base, plugins: { legend: { display: false } }, scales: { x: { ...noGrid, title: { display: true, text: 'risk score range' } }, y: { ...grid, beginAtZero: true, ticks: { precision: 0 } } } }} /></div>;
}

export function MatrixBar({ matrix }) {
  const keys = ['url', 'email', 'sms'];
  return <div className="h-60"><Bar data={{ labels: keys.map((k) => TYPE_LABEL[k]), datasets: VERDICTS.map((v) => ({ label: v, data: keys.map((k) => matrix[k]?.[v] || 0), backgroundColor: VERDICT_COLORS[v], borderRadius: 4 })) }}
    options={{ ...base, plugins: { legend: { position: 'bottom' } }, scales: { x: { ...noGrid, stacked: true }, y: { ...grid, stacked: true, beginAtZero: true, ticks: { precision: 0 } } } }} /></div>;
}

export function Trend({ labels, values, label = 'Scans' }) {
  return <div className="h-56"><Line data={{ labels, datasets: [{ label, data: values, borderColor: '#22d3ee', backgroundColor: 'rgba(34,211,238,.15)', fill: true, tension: 0.35, pointRadius: 3 }] }}
    options={{ ...base, plugins: { legend: { display: false } }, scales: { x: noGrid, y: { ...grid, beginAtZero: true, ticks: { precision: 0 } } } }} /></div>;
}
