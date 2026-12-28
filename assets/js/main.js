/* ==========================================================================
   Adwaitham — Lightweight Site UI (Zero External Dependencies)
   ========================================================================== */

(() => {
  'use strict';

  const THEME_KEY = 'adwaitham_theme';
  const THEMES = ['dark', 'oled', 'light'];

  /* ------------------------------------------------------------------------
     1. Site Theme Switcher (Dark -> OLED -> Light)
     ------------------------------------------------------------------------ */
  function applySiteTheme(theme) {
    const next = THEMES.includes(theme) ? theme : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    try {
      localStorage.setItem(THEME_KEY, next);
    } catch (_) {
      // Ignore storage restrictions
    }
    const btn = document.querySelector('[data-theme-cycle]');
    if (btn) {
      btn.setAttribute('title', `Theme: ${next.toUpperCase()} (click to switch)`);
      btn.setAttribute('aria-label', `Switch theme (current: ${next})`);
    }
  }

  let savedTheme = 'dark';
  try {
    savedTheme = localStorage.getItem(THEME_KEY) || 'dark';
  } catch (_) {
    savedTheme = 'dark';
  }
  applySiteTheme(savedTheme);

  document.addEventListener('DOMContentLoaded', () => {
    const themeBtn = document.querySelector('[data-theme-cycle]');
    if (themeBtn) {
      themeBtn.addEventListener('click', () => {
        const cur = document.documentElement.getAttribute('data-theme') || 'dark';
        const next = THEMES[(THEMES.indexOf(cur) + 1) % THEMES.length];
        applySiteTheme(next);
      });
    }

    /* ----------------------------------------------------------------------
       2. Mobile Navigation Drawer
       ---------------------------------------------------------------------- */
    const menuBtn = document.querySelector('[data-menu-toggle]');
    const nav = document.querySelector('.site-nav');
    if (menuBtn && nav) {
      menuBtn.addEventListener('click', () => {
        const isOpen = nav.classList.toggle('open');
        menuBtn.setAttribute('aria-expanded', String(isOpen));
      });
      document.addEventListener('click', (e) => {
        if (nav.classList.contains('open') && !nav.contains(e.target) && !menuBtn.contains(e.target)) {
          nav.classList.remove('open');
          menuBtn.setAttribute('aria-expanded', 'false');
        }
      });
    }

    /* ----------------------------------------------------------------------
       3. Scroll Reveal Observer (immediately reveals in-viewport elements)
       ---------------------------------------------------------------------- */
    const reveals = document.querySelectorAll('.reveal');
    if (reveals.length && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      if ('IntersectionObserver' in window) {
        const vh = window.innerHeight || document.documentElement.clientHeight;
        const pending = [];
        reveals.forEach((el) => {
          const rect = el.getBoundingClientRect();
          if (rect.top < vh * 1.15) {
            el.classList.add('is-visible');
          } else {
            pending.push(el);
          }
        });
        if (pending.length) {
          document.documentElement.classList.add('has-reveal');
          const io = new IntersectionObserver(
            (entries) => {
              entries.forEach((entry) => {
                if (entry.isIntersecting) {
                  entry.target.classList.add('is-visible');
                  io.unobserve(entry.target);
                }
              });
            },
            { threshold: 0.01, rootMargin: '80px 0px 80px 0px' }
          );
          pending.forEach((el) => io.observe(el));
        }
      }
    }

    /* ----------------------------------------------------------------------
       4. Screenshot Lightbox
       ---------------------------------------------------------------------- */
    const zoomables = document.querySelectorAll('[data-lightbox-src]');
    if (zoomables.length) {
      const box = document.createElement('div');
      box.className = 'lightbox';
      box.setAttribute('role', 'dialog');
      box.setAttribute('aria-modal', 'true');
      box.setAttribute('aria-label', 'Image preview');
      box.innerHTML =
        '<button type="button" class="lightbox-close" aria-label="Close preview">' +
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>' +
        '</button>' +
        '<div class="lightbox-inner">' +
        '<img class="lightbox-img" alt="" />' +
        '<div class="lightbox-caption"></div>' +
        '</div>';
      document.body.appendChild(box);

      const boxImg = box.querySelector('.lightbox-img');
      const boxCap = box.querySelector('.lightbox-caption');
      const closeBtn = box.querySelector('.lightbox-close');

      const closeBox = () => box.classList.remove('open');
      closeBtn.addEventListener('click', closeBox);
      box.addEventListener('click', (e) => {
        if (e.target === box) closeBox();
      });
      document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && box.classList.contains('open')) closeBox();
      });

      zoomables.forEach((el) => {
        el.addEventListener('click', () => {
          boxImg.src = el.getAttribute('data-lightbox-src') || '';
          boxImg.alt = el.getAttribute('data-lightbox-caption') || 'Preview';
          boxCap.textContent = el.getAttribute('data-lightbox-caption') || '';
          box.classList.add('open');
          closeBtn.focus();
        });
      });
    }
  });
})();
