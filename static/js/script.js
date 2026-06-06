/* Luxury Salon - main JS */
document.addEventListener('DOMContentLoaded', () => {

  // Mobile nav toggle
  const toggle = document.querySelector('.nav-toggle');
  const links  = document.querySelector('.nav-links');
  if (toggle && links) {
    toggle.addEventListener('click', () => links.classList.toggle('open'));
  }

  // Auto-hide flash messages
  document.querySelectorAll('.flash').forEach(el => {
    setTimeout(() => {
      el.style.opacity = '0';
      el.style.transform = 'translateX(120%)';
      setTimeout(() => el.remove(), 400);
    }, 4000);
  });

  // Scroll-reveal for cards
  const obs = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.style.opacity = 1;
        e.target.style.transform = 'translateY(0)';
        obs.unobserve(e.target);
      }
    });
  }, { threshold: 0.12 });

  document.querySelectorAll('.card, .feature, .testimonial, .item').forEach(el => {
    el.style.opacity = 0;
    el.style.transform = 'translateY(30px)';
    el.style.transition = 'opacity .6s ease, transform .6s ease';
    obs.observe(el);
  });

  // Simple testimonial slider (auto rotate highlight)
  const t = document.querySelectorAll('.testimonial');
  if (t.length > 0) {
    let i = 0;
    setInterval(() => {
      t.forEach(x => x.style.borderColor = 'rgba(212,175,55,.25)');
      t[i % t.length].style.borderColor = '#d4af37';
      i++;
    }, 2500);
  }

  // Mobile sidebar toggle (admin)
  const menuBtn = document.querySelector('.menu-btn');
  const side    = document.querySelector('.sidebar');
  if (menuBtn && side) {
    menuBtn.addEventListener('click', () => side.classList.toggle('open'));
  }
});
