/* HealthPulse HMS Main JavaScript */

document.addEventListener('DOMContentLoaded', () => {
  // 1. Dark / Light Mode Switcher
  const themeToggleBtn = document.getElementById('theme-toggle-btn');
  const currentTheme = localStorage.getItem('hms_theme') || 'light';
  
  if (currentTheme === 'dark') {
    document.documentElement.setAttribute('data-theme', 'dark');
    updateThemeIcon('dark');
  }

  if (themeToggleBtn) {
    themeToggleBtn.addEventListener('click', () => {
      let activeTheme = document.documentElement.getAttribute('data-theme');
      let newTheme = activeTheme === 'dark' ? 'light' : 'dark';
      
      document.documentElement.setAttribute('data-theme', newTheme);
      localStorage.setItem('hms_theme', newTheme);
      updateThemeIcon(newTheme);
    });
  }

  function updateThemeIcon(theme) {
    if (!themeToggleBtn) return;
    const icon = themeToggleBtn.querySelector('i');
    if (icon) {
      if (theme === 'dark') {
        icon.className = 'fas fa-sun text-warning';
      } else {
        icon.className = 'fas fa-moon text-secondary';
      }
    }
  }

  // 2. Mobile Sidebar Toggle
  const sidebarToggleBtn = document.getElementById('sidebar-toggle');
  const sidebar = document.querySelector('.sidebar');
  if (sidebarToggleBtn && sidebar) {
    sidebarToggleBtn.addEventListener('click', () => {
      sidebar.classList.toggle('show');
    });
  }

  // 3. Billing Instant Auto-Calculation (Form helper)
  const billingForm = document.getElementById('billing-form');
  if (billingForm) {
    const consultationInput = document.getElementById('consultation_fee');
    const medicineInput = document.getElementById('medicine_charges');
    const labInput = document.getElementById('lab_charges');
    const roomInput = document.getElementById('room_charges');
    const otherInput = document.getElementById('other_charges');
    const discountInput = document.getElementById('discount');
    const taxInput = document.getElementById('tax');
    const amountPaidInput = document.getElementById('amount_paid');

    const totalDisplay = document.getElementById('calculated_total');
    const balanceDisplay = document.getElementById('calculated_balance');

    function updateBillingCalculations() {
      const c = parseFloat(consultationInput?.value || 0);
      const m = parseFloat(medicineInput?.value || 0);
      const l = parseFloat(labInput?.value || 0);
      const r = parseFloat(roomInput?.value || 0);
      const o = parseFloat(otherInput?.value || 0);

      const subtotal = c + m + l + r + o;
      const discount = parseFloat(discountInput?.value || 0);
      const taxable = Math.max(0, subtotal - discount);
      const taxRate = parseFloat(taxInput?.value || 0);
      const taxAmount = taxable * (taxRate / 100);

      const grandTotal = (taxable + taxAmount).toFixed(2);
      const paid = parseFloat(amountPaidInput?.value || 0);
      const balance = Math.max(0, grandTotal - paid).toFixed(2);

      if (totalDisplay) totalDisplay.textContent = '₹' + grandTotal;
      if (balanceDisplay) balanceDisplay.textContent = '₹' + balance;
    }

    const calcInputs = [consultationInput, medicineInput, labInput, roomInput, otherInput, discountInput, taxInput, amountPaidInput];
    calcInputs.forEach(input => {
      if (input) input.addEventListener('input', updateBillingCalculations);
    });
    updateBillingCalculations();
  }
});

// Prescription Dynamic Medicine Row Helper
function addMedicineRow() {
  const container = document.getElementById('medicine-items-container');
  if (!container) return;

  const row = document.createElement('div');
  row.className = 'row g-2 mb-2 medicine-item-row align-items-center';
  row.innerHTML = `
    <div class="col-md-3">
      <input type="text" name="medicine[]" class="form-control" placeholder="e.g. Paracetamol 500mg" required>
    </div>
    <div class="col-md-2">
      <input type="text" name="dosage[]" class="form-control" placeholder="e.g. 1 tablet" required>
    </div>
    <div class="col-md-2">
      <input type="text" name="frequency[]" class="form-control" placeholder="e.g. Twice daily" required>
    </div>
    <div class="col-md-2">
      <input type="text" name="duration[]" class="form-control" placeholder="e.g. 5 days" required>
    </div>
    <div class="col-md-2">
      <input type="text" name="item_instructions[]" class="form-control" placeholder="e.g. After food">
    </div>
    <div class="col-md-1 text-end">
      <button type="button" class="btn btn-outline-danger btn-sm" onclick="this.closest('.medicine-item-row').remove()">
        <i class="fas fa-trash"></i>
      </button>
    </div>
  `;
  container.appendChild(row);
}
