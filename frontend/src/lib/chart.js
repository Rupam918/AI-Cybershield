import { Chart as ChartJS, ArcElement, BarElement, CategoryScale, LinearScale, LineElement, PointElement, Tooltip, Legend, Filler } from 'chart.js';

ChartJS.register(ArcElement, BarElement, CategoryScale, LinearScale, LineElement, PointElement, Tooltip, Legend, Filler);
ChartJS.defaults.color = '#94a3b8';
ChartJS.defaults.font.family = 'Inter, system-ui, sans-serif';
ChartJS.defaults.borderColor = 'rgba(148,163,184,0.10)';
ChartJS.defaults.plugins.tooltip.backgroundColor = '#0e1a36';
ChartJS.defaults.plugins.tooltip.borderColor = 'rgba(34,211,238,.35)';
ChartJS.defaults.plugins.tooltip.borderWidth = 1;
ChartJS.defaults.plugins.tooltip.padding = 10;
ChartJS.defaults.plugins.legend.labels.usePointStyle = true;
ChartJS.defaults.plugins.legend.labels.boxWidth = 8;

export const VERDICT_COLORS = { Safe: '#34d399', Suspicious: '#fbbf24', 'High Risk': '#f87171' };
export const VERDICTS = ['Safe', 'Suspicious', 'High Risk'];
export const TYPE_LABEL = { url: 'URL', email: 'Email', sms: 'SMS' };
export const TYPE_COLORS = { url: '#22d3ee', email: '#3b82f6', sms: '#a78bfa' };
