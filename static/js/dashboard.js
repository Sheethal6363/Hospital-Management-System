/* Dashboard Chart.js Integration */

document.addEventListener('DOMContentLoaded', () => {
  const appointmentCanvas = document.getElementById('appointmentStatusChart');
  const specCanvas = document.getElementById('doctorSpecChart');
  const revenueCanvas = document.getElementById('revenueChart');
  const patientCanvas = document.getElementById('patientsChart');

  if (!appointmentCanvas && !revenueCanvas) return;

  fetch('/api/dashboard/stats')
    .then(response => response.json())
    .then(data => {
      // 1. Appointment Status Doughnut Chart
      if (appointmentCanvas) {
        const statuses = Object.keys(data.appointment_status || {});
        const counts = Object.values(data.appointment_status || {});
        new Chart(appointmentCanvas, {
          type: 'doughnut',
          data: {
            labels: statuses.length ? statuses : ['Scheduled', 'Confirmed', 'Completed'],
            datasets: [{
              data: counts.length ? counts : [5, 10, 8],
              backgroundColor: ['#f59e0b', '#3b82f6', '#10b981', '#ef4444', '#64748b'],
              borderWidth: 0
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: { position: 'bottom' }
            }
          }
        });
      }

      // 2. Doctor Specialization Polar Area / Pie Chart
      if (specCanvas) {
        const specs = Object.keys(data.specializations || {});
        const counts = Object.values(data.specializations || {});
        new Chart(specCanvas, {
          type: 'pie',
          data: {
            labels: specs.length ? specs : ['Cardiology', 'Pediatrics', 'Neurology', 'Dermatology'],
            datasets: [{
              data: counts.length ? counts : [3, 2, 2, 4],
              backgroundColor: ['#0d9488', '#06b6d4', '#3b82f6', '#8b5cf6', '#ec4899', '#f97316'],
              borderWidth: 0
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: { position: 'bottom' }
            }
          }
        });
      }

      // 3. Monthly Revenue Bar Chart
      if (revenueCanvas) {
        const months = Object.keys(data.revenue_by_month || {});
        const revenues = Object.values(data.revenue_by_month || {});
        new Chart(revenueCanvas, {
          type: 'bar',
          data: {
            labels: months.length ? months : ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            datasets: [{
              label: 'Revenue (₹)',
              data: revenues.length ? revenues : [1200, 1800, 2400, 3100, 2800, 4200],
              backgroundColor: '#0d9488',
              borderRadius: 6
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
              y: { beginAtZero: true }
            }
          }
        });
      }

      // 4. Patients Growth Line Chart
      if (patientCanvas) {
        const months = Object.keys(data.patients_by_month || {});
        const patientCounts = Object.values(data.patients_by_month || {});
        new Chart(patientCanvas, {
          type: 'line',
          data: {
            labels: months.length ? months : ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            datasets: [{
              label: 'New Patients',
              data: patientCounts.length ? patientCounts : [4, 8, 12, 18, 25, 30],
              borderColor: '#3b82f6',
              backgroundColor: 'rgba(59, 130, 246, 0.1)',
              fill: true,
              tension: 0.3
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
              y: { beginAtZero: true }
            }
          }
        });
      }
    })
    .catch(err => console.error('Dashboard Stats Error:', err));
});
