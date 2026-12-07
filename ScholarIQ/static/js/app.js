/* Student Success AI - Application JS */

document.addEventListener('DOMContentLoaded', function () {
  // Mobile Sidebar Toggle
  const sidebarToggle = document.getElementById('sidebar-toggle');
  const sidebar = document.querySelector('.sidebar');
  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener('click', function () {
      sidebar.classList.toggle('open');
    });
  }

  // Global Search Palette (Ctrl+K or Header Input)
  const searchInput = document.getElementById('global-search-input');
  const searchModal = document.getElementById('search-modal');
  const searchResultsContainer = document.getElementById('search-results');

  if (searchInput) {
    let timeoutId;
    searchInput.addEventListener('input', function (e) {
      clearTimeout(timeoutId);
      const query = e.target.value.trim();
      if (query.length < 2) {
        if (searchResultsContainer) searchResultsContainer.innerHTML = '';
        return;
      }

      timeoutId = setTimeout(() => {
        fetch(`/api/search?q=${encodeURIComponent(query)}`)
          .then(res => res.json())
          .then(data => {
            if (!searchResultsContainer) return;
            if (data.length === 0) {
              searchResultsContainer.innerHTML = '<div class="p-3 text-muted text-center">No matching students found.</div>';
              return;
            }
            let html = '';
            data.forEach(item => {
              const badgeClass = item.risk_level === 'HIGH' ? 'badge-high' : (item.risk_level === 'MODERATE' ? 'badge-mod' : 'badge-low');
              html += `
                <a href="${item.url}" class="search-result-item d-flex align-items-center justify-content-between p-2 border-bottom text-decoration-none">
                  <div>
                    <div class="fw-bold text-dark">${item.title}</div>
                    <div class="small text-muted">${item.subtitle}</div>
                  </div>
                  <span class="badge ${badgeClass}">${item.risk_level} SIGNAL</span>
                </a>
              `;
            });
            searchResultsContainer.innerHTML = html;
          })
          .catch(err => console.error('Search error:', err));
      }, 250);
    });
  }

  // Table Filter & Search helper for Educator Student Table
  const tableSearchInput = document.getElementById('table-search-input');
  const deptFilterSelect = document.getElementById('dept-filter-select');
  const riskFilterSelect = document.getElementById('risk-filter-select');
  const studentRows = document.querySelectorAll('.student-table-row');

  function filterTable() {
    if (!studentRows.length) return;
    const query = tableSearchInput ? tableSearchInput.value.toLowerCase().trim() : '';
    const dept = deptFilterSelect ? deptFilterSelect.value : 'ALL';
    const risk = riskFilterSelect ? riskFilterSelect.value : 'ALL';

    studentRows.forEach(row => {
      const nameText = row.getAttribute('data-name').toLowerCase();
      const codeText = row.getAttribute('data-code').toLowerCase();
      const rowDept = row.getAttribute('data-dept');
      const rowRisk = row.getAttribute('data-risk');

      const matchesSearch = !query || nameText.includes(query) || codeText.includes(query);
      const matchesDept = dept === 'ALL' || rowDept === dept;
      const matchesRisk = risk === 'ALL' || rowRisk === risk;

      if (matchesSearch && matchesDept && matchesRisk) {
        row.style.display = '';
      } else {
        row.style.display = 'none';
      }
    });
  }

  if (tableSearchInput) tableSearchInput.addEventListener('input', filterTable);
  if (deptFilterSelect) deptFilterSelect.addEventListener('change', filterTable);
  if (riskFilterSelect) riskFilterSelect.addEventListener('change', filterTable);
});

// Toast notification helper
function showToast(message, type = 'info') {
  const container = document.getElementById('toast-container');
  if (!container) return;
  
  const toast = document.createElement('div');
  toast.className = `alert alert-${type} shadow-sm border-0 alert-dismissible fade show`;
  toast.style.minWidth = '280px';
  toast.innerHTML = `
    ${message}
    <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
  `;
  container.appendChild(toast);

  setTimeout(() => {
    toast.remove();
  }, 4000);
}
