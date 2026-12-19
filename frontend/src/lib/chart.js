import { Chart as ChartJS, ArcElement, BarElement, CategoryScale, LinearScale, LineElement, PointElement, Tooltip, Legend, Filler } from 'chart.js';

ChartJS.register(ArcElement, BarElement, CategoryScale, LinearScale, LineElement, PointElement, Tooltip, Legend, Filler);
ChartJS.defaults.color = '#4f5c6a';
ChartJS.defaults.font.family = '"Public Sans", system-ui, sans-serif';
ChartJS.defaults.borderColor = 'rgba(15,23,32,0.10)';
ChartJS.defaults.plugins.tooltip.backgroundColor = '#0f1720';
ChartJS.defaults.plugins.tooltip.borderColor = 'rgba(34,211,238,.35)';
ChartJS.defaults.plugins.tooltip.borderWidth = 1;
ChartJS.defaults.plugins.tooltip.padding = 10;
ChartJS.defaults.plugins.legend.labels.usePointStyle = true;
ChartJS.defaults.plugins.legend.labels.boxWidth = 8;

export const VERDICT_COLORS = { Safe: '#1b9558', Suspicious: '#c78200', 'High Risk': '#d33f33' };
export const VERDICTS = ['Safe', 'Suspicious', 'High Risk'];
export const TYPE_LABEL = { url: 'URL', email: 'Email', sms: 'SMS' };
export const TYPE_COLORS = { url: '#4348d6', email: '#0f1720', sms: '#8a95a5' };
