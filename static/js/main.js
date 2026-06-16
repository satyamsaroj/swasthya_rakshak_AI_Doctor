// Advanced UI Enhancements for MediAI

// Dark Mode Toggle
function toggleDarkMode() {
  const body = document.body;
  body.classList.toggle('data-bs-theme-dark');
  localStorage.setItem('darkMode', body.classList.contains('data-bs-theme-dark'));
}

// Load dark mode preference
document.addEventListener('DOMContentLoaded', function() {
  const darkMode = localStorage.getItem('darkMode') === 'true';
  if (darkMode) {
    document.body.classList.add('data-bs-theme-dark');
  }
});

// Symptom Chips (Advanced symptom input - replace textarea)
let symptoms = []; // Array of {symptom, severity, days}

function initSymptomChips() {
  const container = document.getElementById('symptom-chips-container');
  if (!container) return;

  // Load existing textarea if any (for backward)
  const textarea = document.getElementById('symptom_list');
  if (textarea && textarea.value.trim()) {
    const lines = textarea.value.trim().split('\\n').filter(l => l.trim());
    lines.forEach(line => {
      const parts = line.split(':');
      if (parts.length === 3) {
        symptoms.push({
          symptom: parts[0].trim(),
          severity: parts[1].trim(),
          days: parts[2].trim()
        });
      }
    });
    textarea.style.display = 'none';
    renderChips();
  }
}

function addSymptom() {
  const symptomSelect = document.getElementById('symptom_select');
  const severitySelect = document.getElementById('severity');
  const daysInput = document.getElementById('days');

  const symptom = symptomSelect.value;
  const severity = severitySelect.value;
  const days = daysInput.value;

  if (!symptom) {
    showToast('Please select a symptom', 'warning');
    return;
  }

  symptoms.push({symptom, severity, days});

  // Reset form
  symptomSelect.selectedIndex = 0;
  severitySelect.selectedIndex = 0;
  daysInput.value = '1';

  renderChips();
}

function removeSymptom(index) {
  symptoms.splice(index, 1);
  renderChips();
}

function renderChips() {
  const container = document.getElementById('symptom-chips-container');
  container.innerHTML = '';

  symptoms.forEach((sym, index) => {
    const chip = document.createElement('span');
    chip.className = 'badge bg-primary me-2 mb-2 p-2 fs-6 position-relative';
    chip.innerHTML = `
      ${sym.symptom} (S:${sym.severity} D:${sym.days})
      <button type="button" class="btn-close btn-close-white ms-2" onclick="removeSymptom(${index})"></button>
    `;
    container.appendChild(chip);
  });

  // Update hidden textarea for form submit
  const textarea = document.getElementById('symptom_list');
  if (textarea) {
    textarea.value = symptoms.map(s => `${s.symptom}:${s.severity}:${s.days}`).join('\\n');
  }
}

// Toast notifications
function showToast(message, type = 'info') {
  const toast = document.createElement('div');
  toast.className = `toast align-items-center text-white bg-${type === 'success' ? 'success' : type === 'warning' ? 'warning' : 'primary'} border-0 position-fixed top-0 end-0 m-3`;
  toast.setAttribute('role', 'alert');
  toast.innerHTML = `
    <div class="d-flex">
      <div class="toast-body">${message}</div>
      <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
    </div>
  `;
  document.body.appendChild(toast);
  const bsToast = new bootstrap.Toast(toast);
  bsToast.show();
  setTimeout(() => toast.remove(), 5000);
}

// Charts for results (Chart.js)
function renderResultsChart(results) {
  const ctx = document.getElementById('resultsChart')?.getContext('2d');
  if (!ctx || !results) return;

  const labels = results.map(r => r[0]);
  const data = results.map(r => r[1]);
  new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{
        data,
        backgroundColor: ['#0d6efd', '#198754', '#fd7e14']
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { position: 'bottom' },
        title: { display: true, text: 'Diagnosis Confidence Distribution' }
      }
    }
  });
}

// Loading spinner
function showLoading() {
  const loader = document.getElementById('loadingSpinner');
  if (loader) loader.style.display = 'block';
}

function hideLoading() {
  const loader = document.getElementById('loadingSpinner');
  if (loader) loader.style.display = 'none';
}

// Form submit loading
document.addEventListener('DOMContentLoaded', function() {
  const form = document.querySelector('form[action="/predict"]');
  if (form) {
    form.addEventListener('submit', function() {
      showLoading();
    });
  }
  initSymptomChips();
});

// Export functions for onclick
window.addSymptom = addSymptom;
window.removeSymptom = removeSymptom;
window.toggleDarkMode = toggleDarkMode;
window.renderResultsChart = renderResultsChart;
