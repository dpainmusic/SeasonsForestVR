// Mobile nav toggle
const navToggle = document.getElementById('navToggle');
const header = document.querySelector('.site-header');

if (navToggle) {
  navToggle.addEventListener('click', () => {
    const isOpen = header.classList.toggle('nav-open');
    navToggle.setAttribute('aria-expanded', String(isOpen));
  });

  document.querySelectorAll('.nav a').forEach((link) => {
    link.addEventListener('click', () => {
      header.classList.remove('nav-open');
      navToggle.setAttribute('aria-expanded', 'false');
    });
  });
}

// Footer year
const yearEl = document.getElementById('year');
if (yearEl) yearEl.textContent = new Date().getFullYear();

// Ambient waveform animation in the hero
(function initWaveform() {
  const canvas = document.getElementById('waveform');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  let width, height, dpr;

  function resize() {
    dpr = window.devicePixelRatio || 1;
    width = canvas.clientWidth;
    height = canvas.clientHeight;
    canvas.width = width * dpr;
    canvas.height = height * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  window.addEventListener('resize', resize);
  resize();

  const bars = 90;
  let t = 0;
  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function draw() {
    ctx.clearRect(0, 0, width, height);
    const barWidth = width / bars;
    for (let i = 0; i < bars; i++) {
      const phase = i * 0.35 + t;
      const amp = (Math.sin(phase) * 0.5 + 0.5) * (Math.sin(i * 0.15) * 0.3 + 0.7);
      const h = amp * height * 0.55;
      const x = i * barWidth;
      const y = height - h;
      const hueMix = i / bars;
      ctx.fillStyle = hueMix > 0.5
        ? `rgba(255, 90, 60, ${0.15 + amp * 0.25})`
        : `rgba(79, 209, 197, ${0.15 + amp * 0.25})`;
      ctx.fillRect(x, y, barWidth * 0.6, h);
    }
    if (!prefersReducedMotion) {
      t += 0.02;
      requestAnimationFrame(draw);
    }
  }

  draw();
})();
