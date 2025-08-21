// Parse DATA injected in template
const results = DATA;

// Helper: format INR
function inr(x) {
  try {
    return (Number(x)).toLocaleString('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 });
  } catch (e) {
    return '₹' + Math.round(x);
  }
}

// Fill summary cards
document.getElementById('invNo').innerText = inr(results.no_step.invested);
document.getElementById('fvNo').innerText = inr(results.no_step.future_value);
document.getElementById('invStep').innerText = inr(results.with_step.invested);
document.getElementById('fvStep').innerText = inr(results.with_step.future_value);

// Build year-wise table and chart labels
const years = results.year_breakdown.map(r => r.year);
const fvNoSeries = results.year_breakdown.map(r => r.fv_no_step);
const realNoSeries = results.year_breakdown.map(r => r.real_no_step);
const fvStepSeries = results.year_breakdown.map(r => r.fv_with_step);
const realStepSeries = results.year_breakdown.map(r => r.real_with_step);

// populate table
const tbody = document.querySelector('#yearTable tbody');
tbody.innerHTML = '';
results.year_breakdown.forEach(row => {
  const tr = document.createElement('tr');
  tr.innerHTML = `
    <td>${row.year}</td>
    <td>${inr(row.invested_no_step)}</td>
    <td>${inr(row.fv_no_step)}</td>
    <td>${inr(row.real_no_step)}</td>
    <td>${inr(row.invested_with_step)}</td>
    <td>${inr(row.fv_with_step)}</td>
    <td>${inr(row.real_with_step)}</td>
  `;
  tbody.appendChild(tr);
});

// Chart.js: plot the series
const ctx = document.getElementById('growthChart').getContext('2d');
const chart = new Chart(ctx, {
  type: 'line',
  data: {
    labels: years,
    datasets: [
      { label: 'FV - No Step (Nominal)', data: fvNoSeries, fill: false, tension: 0.3 },
      { label: 'FV - With Step (Nominal)', data: fvStepSeries, fill: false, tension: 0.3 },
      { label: 'Real FV - No Step', data: realNoSeries, fill: false, borderDash: [5,5], tension: 0.3 },
      { label: 'Real FV - With Step', data: realStepSeries, fill: false, borderDash: [5,5], tension: 0.3 }
    ]
  },
  options: {
    responsive: true,
    interaction: { mode: 'index', intersect: false },
    plugins: {
      tooltip: {
        callbacks: {
          label: ctx => {
            return ctx.dataset.label + ': ' + inr(ctx.parsed.y);
          }
        }
      }
    },
    scales: {
      y: {
        ticks: {
          callback: value => {
            // short format e.g., ₹1,23,456
            return Number(value).toLocaleString('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 });
          }
        }
      }
    }
  }
});

// PDF export using html2canvas + jsPDF
document.getElementById('downloadPdf').addEventListener('click', async () => {
  const docArea = document.getElementById('reportArea');

  // temporarily increase background to white for better capture
  docArea.style.background = '#ffffff';
  // capture
  const canvas = await html2canvas(docArea, { scale: 2, useCORS: true });
  // create PDF
  const { jsPDF } = window.jspdf;
  const pdf = new jsPDF('p', 'mm', 'a4');

  // convert canvas to image
  const imgData = canvas.toDataURL('image/png');

  // calculate width/height to fit A4
  const pageWidth = 210;
  const pageHeight = (canvas.height * pageWidth) / canvas.width;

  pdf.addImage(imgData, 'PNG', 0, 0, pageWidth, pageHeight);
  pdf.save('sip-report.pdf');

  // restore
  docArea.style.background = '';
});
