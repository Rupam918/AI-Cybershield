import {
  ArcElement, BarElement, CategoryScale, Chart as ChartJS, Filler, Legend, LinearScale, LineElement, PointElement, Tooltip,
} from "chart.js";

ChartJS.register(ArcElement, BarElement, CategoryScale, Filler, Legend, LinearScale, LineElement, PointElement, Tooltip);

ChartJS.defaults.color = "#94a3b8";
ChartJS.defaults.font.family = "Inter, system-ui, sans-serif";
ChartJS.defaults.font.size = 12;
ChartJS.defaults.borderColor = "rgba(148,163,184,0.10)";
ChartJS.defaults.plugins.legend.labels.usePointStyle = true;
ChartJS.defaults.plugins.legend.labels.boxWidth = 8;
ChartJS.defaults.plugins.tooltip.backgroundColor = "#0b1224";
ChartJS.defaults.plugins.tooltip.borderColor = "rgba(34,211,238,0.35)";
ChartJS.defaults.plugins.tooltip.borderWidth = 1;
ChartJS.defaults.plugins.tooltip.padding = 10;
ChartJS.defaults.plugins.tooltip.titleColor = "#fff";

export const COLORS = { Safe: "#34d399", Suspicious: "#fbbf24", "High Risk": "#fb7185", cyan: "#22d3ee", blue: "#3b82f6", violet: "#a78bfa" };

export const gridOpts = { grid: { color: "rgba(148,163,184,0.08)" }, ticks: { precision: 0 }, beginAtZero: true };
