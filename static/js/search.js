/* Dynamic Live Search Handler */

document.addEventListener('DOMContentLoaded', () => {
  const globalSearchInput = document.getElementById('global-search-input');
  const globalSearchResults = document.getElementById('global-search-results');

  if (!globalSearchInput || !globalSearchResults) return;

  let debounceTimer;

  globalSearchInput.addEventListener('input', (e) => {
    const query = e.target.value.trim();
    clearTimeout(debounceTimer);

    if (query.length < 2) {
      globalSearchResults.style.display = 'none';
      globalSearchResults.innerHTML = '';
      return;
    }

    debounceTimer = setTimeout(() => {
      fetch(`/api/search/patients?q=${encodeURIComponent(query)}`)
        .then(res => res.json())
        .then(patients => {
          if (!patients || patients.length === 0) {
            globalSearchResults.innerHTML = '<div class="p-3 text-muted">No matching records found.</div>';
          } else {
            let html = '<div class="list-group list-group-flush">';
            patients.forEach(p => {
              html += `
                <a href="${p.url}" class="list-group-item list-group-item-action d-flex justify-content-between align-items-center">
                  <div>
                    <strong>${p.name}</strong>
                    <div class="small text-muted">${p.patient_id} • Phone: ${p.phone}</div>
                  </div>
                  <span class="badge bg-primary rounded-pill">View</span>
                </a>
              `;
            });
            html += '</div>';
            globalSearchResults.innerHTML = html;
          }
          globalSearchResults.style.display = 'block';
        })
        .catch(err => console.error('Global search error:', err));
    }, 250);
  });

  document.addEventListener('click', (e) => {
    if (!globalSearchInput.contains(e.target) && !globalSearchResults.contains(e.target)) {
      globalSearchResults.style.display = 'none';
    }
  });
});
