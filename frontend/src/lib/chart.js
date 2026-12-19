import { Chart as ChartJS, ArcElement, BarElement, CategoryScale, LinearScale, LineElement, PointElement, Tooltip, Legend, Filler } from 'chart.js';

ChartJS.register(ArcElement, BarElement, CategoryScale, LinearScale, LineElement, PointElement, Tooltip, Legend, Filler);
ChartJS.defaults.color = '#8d9cc0';
ChartJS.defaults.font.family = 'Manrope, system-ui, sans-serif';
ChartJS.defaults.borderColor = 'rgba(141,156,192,0.12)';
ChartJS.defaults.plugins.tooltip.backgroundColor = '#0a1530';
ChartJS.defaults.plugins.tooltip.borderColor = 'rgba(77,134,255,.6)';
ChartJS.defaults.plugins.tooltip.borderWidth = 1;
ChartJS.defaults.plugins.tooltip.padding = 10;
ChartJS.defaults.plugins.legend.labels.usePointStyle = true;
ChartJS.defaults.plugins.legend.labels.boxWidth = 8;

export const VERDICT_COLORS = { Safe: '#34d399', Suspicious: '#fbbf24', 'High Risk': '#f87171' };
export const VERDICTS = ['Safe', 'Suspicious', 'High Risk'];
export const TYPE_LABEL = { url: 'URL', email: 'Email', sms: 'SMS' };
export const TYPE_COLORS = { url: '#4d86ff', email: '#7dd3fc', sms: '#a5b4fc' };
