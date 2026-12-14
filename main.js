/* ============================================================
   main.js — interactions shared by every page
   ============================================================ */

// ---------- Motion Preference ----------
// CSS handles the declarative animations; this covers the ones only JS can
// choose (smooth vs instant scrolling, count-ups).
const reduceMotionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
const prefersReducedMotion = () => reduceMotionQuery.matches;
const scrollBehavior = () => (prefersReducedMotion() ? 'auto' : 'smooth');

const htmlEl = document.documentElement;
const header = document.getElementById('siteHeader');

// ---------- Theme ----------
// The inline script in <head> has already applied the saved theme before
// first paint; this keeps the toggle's state and the browser chrome in sync.
const themeToggle = document.getElementById('themeToggle');
const THEME_COLORS = { light: '#E9ECEF', dark: '#101215' };

function applyTheme(theme) {
  htmlEl.setAttribute('data-theme', theme);
  if (themeToggle) {
    themeToggle.setAttribute('aria-pressed', String(theme === 'dark'));
    themeToggle.setAttribute('aria-label', theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode');
  }
  document.querySelectorAll('meta[name="theme-color"]').forEach((m) => {
    m.setAttribute('content', THEME_COLORS[theme]);
  });
}

applyTheme(localStorage.getItem('theme') || 'dark');

if (themeToggle) {
  themeToggle.addEventListener('click', () => {
    const next = htmlEl.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    localStorage.setItem('theme', next);
    applyTheme(next);
  });
}

// ---------- Mobile Menu ----------
const menuToggle = document.getElementById('menuToggle');
const siteMenu = document.getElementById('siteMenu');

function setMenu(open) {
  if (!header || !menuToggle) return;
  header.classList.toggle('is-open', open);
  menuToggle.setAttribute('aria-expanded', String(open));
  menuToggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
}

if (menuToggle && siteMenu) {
  menuToggle.addEventListener('click', () => {
    setMenu(!header.classList.contains('is-open'));
  });

  siteMenu.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', () => setMenu(false));
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && header.classList.contains('is-open')) {
      setMenu(false);
      menuToggle.focus();
    }
  });

  // Leaving the mobile breakpoint with the menu open would strand the state.
  window.matchMedia('(min-width: 1081px)').addEventListener('change', (e) => {
    if (e.matches) setMenu(false);
  });
}

// ---------- In-page anchors ----------
// Offset by the sticky header so a section heading never lands underneath it.
document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
  anchor.addEventListener('click', (e) => {
    const targetId = anchor.getAttribute('href');
    if (targetId === '#' || targetId.length < 2) return;
    const target = document.querySelector(targetId);
    if (!target) return;
    e.preventDefault();
    const offset = header ? header.offsetHeight + 12 : 0;
    const top = target.getBoundingClientRect().top + window.scrollY - offset;
    window.scrollTo({ top: targetId === '#top' ? 0 : top, behavior: scrollBehavior() });
    history.replaceState(null, '', targetId);
  });
});

// ---------- Scroll Spy ----------
const spyLinks = [...document.querySelectorAll('.site-nav__links a[href^="#"]')];
const spySections = spyLinks
  .map((link) => document.querySelector(link.getAttribute('href')))
  .filter(Boolean);

if (spySections.length) {
  let queued = false;

  const updateSpy = () => {
    queued = false;
    const atBottom = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 10;
    let current = null;

    if (atBottom) {
      current = spySections[spySections.length - 1];
    } else {
      spySections.forEach((section) => {
        if (section.getBoundingClientRect().top <= 160) current = section;
      });
    }

    spyLinks.forEach((link) => {
      const active = current && link.getAttribute('href') === `#${current.id}`;
      link.classList.toggle('active', Boolean(active));
      if (active) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  };

  window.addEventListener('scroll', () => {
    if (queued) return;
    queued = true;
    requestAnimationFrame(updateSpy);
  }, { passive: true });
  updateSpy();
}

// ---------- Scroll Reveal ----------
const revealElements = document.querySelectorAll('.reveal');

if ('IntersectionObserver' in window && !prefersReducedMotion()) {
  const revealObserver = new IntersectionObserver(
    (entries, observer) => {
      // Stagger only across elements entering in the same batch.
      const entering = entries.filter((entry) => entry.isIntersecting);
      entering.forEach((entry, i) => {
        const el = entry.target;
        const delay = entering.length > 1 ? Math.min(i * 70, 280) : 0;
        if (delay) {
          el.style.transitionDelay = `${delay}ms`;
          setTimeout(() => { el.style.transitionDelay = ''; }, delay + 600);
        }
        el.classList.add('visible');
        observer.unobserve(el);
      });
    },
    { threshold: 0.12, rootMargin: '0px 0px -40px 0px' }
  );
  revealElements.forEach((el) => revealObserver.observe(el));
} else {
  revealElements.forEach((el) => el.classList.add('visible'));
}

// ---------- Back to Top ----------
const backToTopBtn = document.getElementById('backToTopBtn');

if (backToTopBtn) {
  window.addEventListener('scroll', () => {
    backToTopBtn.classList.toggle('show', window.scrollY > 600);
  }, { passive: true });

  backToTopBtn.addEventListener('click', () => {
    window.scrollTo({ top: 0, behavior: scrollBehavior() });
  });
}

// ---------- Zoomable Images (case studies) ----------
// The image is moved into the backdrop while expanded, so the backdrop can be
// the scroll container. A position: fixed image cannot be panned, which left
// wide screenshots unreadable on a phone.
const ZOOMABLE = '.eng-highlight__image, .project-showcase__gallery-item';

if (document.querySelector(ZOOMABLE)) {
  const imgBackdrop = document.createElement('div');
  imgBackdrop.className = 'img-backdrop';
  document.body.appendChild(imgBackdrop);

  let imgHome = null; // where to put the image back
  let scrollBeforeExpand = 0;

  document.querySelectorAll(ZOOMABLE).forEach((img) => img.classList.add('zoomable-img'));

  const collapseImage = () => {
    const img = imgBackdrop.querySelector('img.expanded');
    if (img) {
      img.classList.remove('expanded', 'expanded--wide', 'expanded--tall');
      if (imgHome) imgHome.parent.insertBefore(img, imgHome.next);
    }
    imgHome = null;
    imgBackdrop.classList.remove('is-open');
    document.body.style.overflow = '';
    window.scrollTo({ top: scrollBeforeExpand, behavior: 'auto' });
  };

  const expandImage = (img) => {
    if (imgHome) collapseImage();
    scrollBeforeExpand = window.scrollY;
    imgHome = { parent: img.parentNode, next: img.nextSibling };

    // A wide capture needs to render bigger than the viewport to stay legible;
    // a tall one (phone screenshot) already reads at full width.
    const wide = img.naturalWidth >= img.naturalHeight * 1.2;
    img.classList.add('expanded', wide ? 'expanded--wide' : 'expanded--tall');

    imgBackdrop.appendChild(img);
    imgBackdrop.classList.add('is-open');
    imgBackdrop.scrollTop = 0;
    imgBackdrop.scrollLeft = 0;
    document.body.style.overflow = 'hidden';
  };

  document.addEventListener('click', (e) => {
    if (!imgHome && e.target.matches(ZOOMABLE)) {
      expandImage(e.target);
    } else if (imgHome && (e.target === imgBackdrop || e.target.matches('img.expanded'))) {
      collapseImage();
    }
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && imgHome) collapseImage();
  });
}

// ---------- Mermaid diagrams (case studies) ----------
// Loaded on demand from jsDelivr, only on pages that have a diagram. Lives
// here rather than inline so the CSP can forbid inline scripts; the CSP
// allows only the mermaid@10 path on the CDN, not the whole CDN.
const MERMAID_URL = 'https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs';

if (document.querySelector('.mermaid')) {
  import(/* @vite-ignore */ MERMAID_URL)
    .then(({ default: mermaid }) => {
      mermaid.initialize({
        startOnLoad: false,
        theme: 'base',
        themeVariables: {
          primaryColor: '#ffffff',
          primaryTextColor: '#121212',
          primaryBorderColor: '#121212',
          lineColor: '#121212',
          secondaryColor: '#C5F04A',
          tertiaryColor: '#F4F9E2',
          fontFamily: '"Space Grotesk", sans-serif',
        },
      });
      return mermaid.run({ querySelector: '.mermaid' });
    })
    .catch((err) => console.error('Mermaid failed to load', err));

  // Click a diagram to expand it full-screen; click the backdrop, the diagram
  // again, or press Escape to close.
  const backdrop = document.createElement('div');
  backdrop.className = 'img-backdrop mermaid-backdrop';
  document.body.appendChild(backdrop);

  const closeDiagram = () => {
    const open = document.querySelector('.mermaid.expanded');
    if (open) open.classList.remove('expanded');
    backdrop.classList.remove('is-open');
    document.body.style.overflow = '';
  };

  document.addEventListener('click', (e) => {
    if (e.target === backdrop) {
      closeDiagram();
      return;
    }
    const diagram = e.target.closest('.mermaid');
    if (!diagram) return;
    if (diagram.classList.contains('expanded')) {
      closeDiagram();
    } else {
      diagram.classList.add('expanded');
      backdrop.classList.add('is-open');
      document.body.style.overflow = 'hidden';
    }
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && document.querySelector('.mermaid.expanded')) closeDiagram();
  });
}

// ---------- Metric Count-Up ----------
// The authored value stays in the HTML, so with JS off (or reduced motion on)
// the correct figure is already on screen and nothing here needs to run.
const metricEls = document.querySelectorAll('.case-metric__value');

if (metricEls.length && !prefersReducedMotion()) {
  const easeOut = (t) => 1 - Math.pow(1 - t, 3);

  const countUp = (el) => {
    const authored = el.textContent.trim();
    // Preserve any prefix or suffix — "~6s", "9+", "55h" — and animate the digits only.
    const parts = authored.match(/^(\D*?)(\d[\d,]*)(.*)$/);
    if (!parts) return;

    const [, prefix, digits, suffix] = parts;
    const target = parseInt(digits.replace(/,/g, ''), 10);
    if (!Number.isFinite(target) || target < 2) return;

    const grouped = digits.includes(',');
    const duration = 900;
    const started = performance.now();

    const tick = (now) => {
      const progress = Math.min((now - started) / duration, 1);
      const value = Math.round(target * easeOut(progress));
      el.textContent = prefix + (grouped ? value.toLocaleString() : value) + suffix;
      if (progress < 1) requestAnimationFrame(tick);
      else el.textContent = authored;
    };

    requestAnimationFrame(tick);
  };

  const metricObserver = new IntersectionObserver(
    (entries, observer) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        countUp(entry.target);
        observer.unobserve(entry.target);
      });
    },
    { threshold: 0.6 }
  );

  metricEls.forEach((el) => metricObserver.observe(el));
}

// ---------- Reading Progress (case-study pages only) ----------
if (document.querySelector('.project-showcase')) {
  const bar = document.createElement('div');
  bar.className = 'read-progress';
  bar.setAttribute('aria-hidden', 'true');
  document.body.appendChild(bar);

  let queued = false;

  const paint = () => {
    queued = false;
    const max = document.documentElement.scrollHeight - window.innerHeight;
    const ratio = max > 0 ? Math.min(window.scrollY / max, 1) : 0;
    bar.style.transform = `scaleX(${ratio})`;
  };

  const onScroll = () => {
    if (queued) return;
    queued = true;
    requestAnimationFrame(paint);
  };

  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll, { passive: true });
  paint();
}
