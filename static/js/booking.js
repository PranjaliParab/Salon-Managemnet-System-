/* Booking page logic */
document.addEventListener('DOMContentLoaded', () => {
  const dateInput = document.getElementById('booking_date');
  if (dateInput) {
    const today = new Date().toISOString().split('T')[0];
    dateInput.min = today;
  }

  // generate time slots
  const timeSel = document.getElementById('booking_time');
  if (timeSel) {
    const slots = [];
    for (let h = 10; h <= 20; h++) {
      slots.push(`${String(h).padStart(2,'0')}:00`);
      if (h !== 20) slots.push(`${String(h).padStart(2,'0')}:30`);
    }
    slots.forEach(s => {
      const o = document.createElement('option');
      o.value = s; o.textContent = s;
      timeSel.appendChild(o);
    });
  }

  // success modal handling (?booked=1)
  const params = new URLSearchParams(window.location.search);
  if (params.get('booked') === '1') {
    document.getElementById('successModal')?.classList.add('show');
  }
  document.getElementById('closeModal')?.addEventListener('click', () => {
    document.getElementById('successModal')?.classList.remove('show');
  });

  // simple validation
  const form = document.getElementById('bookingForm');
  if (form) {
    form.addEventListener('submit', (e) => {
      const required = ['full_name','email','phone','service_id','booking_date','booking_time'];
      for (const id of required) {
        const f = document.getElementById(id);
        if (f && !f.value.trim()) {
          e.preventDefault();
          alert('Please fill in all required fields.');
          f.focus();
          return;
        }
      }
    });
  }
});
