(() => {
  const dataTag = document.getElementById('alerts-chart-data');
  const canvas = document.getElementById('alertsChart');

  if (!dataTag || !canvas || typeof Chart === 'undefined') {
    return;
  }

  let payload;
  try {
    payload = JSON.parse(dataTag.textContent || '{}');
  } catch {
    payload = {};
  }

  const labels = payload.labels || [];
  const low = payload.low || [];
  const medium = payload.medium || [];
  const high = payload.high || [];

  // eslint-disable-next-line no-new
  new Chart(canvas, {
    type: 'bar',
    data: {
      labels,
      datasets: [
        {
          label: 'Low',
          data: low,
          backgroundColor: 'rgba(13, 202, 240, 0.65)',
          borderColor: 'rgba(13, 202, 240, 1)',
          borderWidth: 1,
          stack: 'alerts'
        },
        {
          label: 'Medium',
          data: medium,
          backgroundColor: 'rgba(255, 193, 7, 0.70)',
          borderColor: 'rgba(255, 193, 7, 1)',
          borderWidth: 1,
          stack: 'alerts'
        },
        {
          label: 'High',
          data: high,
          backgroundColor: 'rgba(220, 53, 69, 0.70)',
          borderColor: 'rgba(220, 53, 69, 1)',
          borderWidth: 1,
          stack: 'alerts'
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: 'bottom', labels: { color: '#e9ecef' } },
        title: { display: false }
      },
      scales: {
        x: {
          stacked: true,
          ticks: { color: '#e9ecef' },
          grid: { color: 'rgba(255,255,255,0.08)' }
        },
        y: {
          stacked: true,
          beginAtZero: true,
          ticks: { color: '#e9ecef', precision: 0 },
          grid: { color: 'rgba(255,255,255,0.08)' }
        }
      }
    }
  });
})();
