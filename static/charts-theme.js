/* =========================================================
   PREMIUM CHART.JS THEME
   E-Commerce Intelligence Platform
========================================================= */

const PREMIUM_CHART_COLORS = [
    '#4F46E5',
    '#3B82F6',
    '#06B6D4',
    '#10B981',
    '#F59E0B',
    '#F97316',
    '#F43F5E',
    '#8B5CF6'
];

/* =========================================================
   GLOBAL DEFAULTS
========================================================= */

Chart.defaults.font.family = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif";
Chart.defaults.font.size = 11;
Chart.defaults.color = '#64748B';
Chart.defaults.animation.duration = 700;
Chart.defaults.animation.easing = 'easeOutQuart';

/* =========================================================
   TOOLTIP
========================================================= */

Chart.defaults.plugins.tooltip = {
    enabled: true,
    backgroundColor: '#0F172A',
    titleColor: '#FFFFFF',
    bodyColor: '#CBD5E1',
    borderColor: 'rgba(255,255,255,0.08)',
    borderWidth: 1,
    padding: 12,
    cornerRadius: 10,
    displayColors: true,
    titleFont: {
        family: "'Inter', sans-serif",
        size: 11,
        weight: '600'
    },
    bodyFont: {
        family: "'Inter', sans-serif",
        size: 11,
        weight: '500'
    }
};

/* =========================================================
   LEGEND
========================================================= */

Chart.defaults.plugins.legend.labels = {
    usePointStyle: true,
    pointStyle: 'circle',
    boxWidth: 7,
    boxHeight: 7,
    padding: 18,
    color: '#64748B',
    font: {
        family: "'Inter', sans-serif",
        size: 10,
        weight: '500'
    }
};

/* =========================================================
   BAR CHARTS
========================================================= */

Chart.defaults.elements.bar.backgroundColor = '#4F46E5';
Chart.defaults.elements.bar.borderColor = '#4F46E5';
Chart.defaults.elements.bar.borderWidth = 0;
Chart.defaults.elements.bar.borderRadius = 7;
Chart.defaults.elements.bar.hoverBackgroundColor = '#4338CA';

/* =========================================================
   LINE CHARTS
========================================================= */

Chart.defaults.elements.line.borderWidth = 2.5;
Chart.defaults.elements.line.tension = 0.35;
Chart.defaults.elements.line.fill = false;

Chart.defaults.elements.point.radius = 3;
Chart.defaults.elements.point.hoverRadius = 5;
Chart.defaults.elements.point.backgroundColor = '#FFFFFF';
Chart.defaults.elements.point.borderWidth = 2;
Chart.defaults.elements.point.borderColor = '#4F46E5';

/* =========================================================
   GRIDLINES
========================================================= */

Chart.defaults.scale.grid.color = 'rgba(148, 163, 184, 0.13)';
Chart.defaults.scale.grid.lineWidth = 1;
Chart.defaults.scale.border.display = false;

Chart.defaults.scale.ticks.color = '#64748B';
Chart.defaults.scale.ticks.font = {
    family: "'Inter', sans-serif",
    size: 10,
    weight: '500'
};

/* =========================================================
   DOUGHNUT / PIE PALETTE
========================================================= */

const premiumDoughnutPlugin = {
    id: 'premiumDoughnutPlugin',
    beforeUpdate(chart) {
        if (
            chart.config.type !== 'doughnut' &&
            chart.config.type !== 'pie'
        ) {
            return;
        }

        chart.data.datasets.forEach(dataset => {
            if (!dataset.backgroundColor) {
                dataset.backgroundColor = PREMIUM_CHART_COLORS.slice(
                    0,
                    dataset.data.length
                );
            }
            dataset.borderColor = '#FFFFFF';
            dataset.borderWidth = 3;
            dataset.hoverBorderWidth = 3;
        });
    }
};

Chart.register(premiumDoughnutPlugin);