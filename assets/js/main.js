/* ==========================================================================
   Adwaitham — Lightweight Site UI (Zero External Dependencies)
   ========================================================================== */

(() => {
  'use strict';

  const THEME_KEY = 'adwaitham_theme';
  const THEMES = ['dark', 'oled', 'light'];
  const THEME_COLORS = {
    dark: '#0B1027',
    oled: '#000000',
    light: '#FFFFFF',
  };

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
    const metaTheme = document.querySelector('meta[name="theme-color"]:not([media])');
    if (metaTheme) {
      metaTheme.setAttribute('content', THEME_COLORS[next] || '#0B1027');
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
      let lastTrigger = null;

      const closeBox = () => {
        if (!box.classList.contains('open')) return;
        box.classList.remove('open');
        boxImg.classList.remove('is-light-sheet');
        if (lastTrigger && typeof lastTrigger.focus === 'function') {
          lastTrigger.focus();
        }
        lastTrigger = null;
      };

      closeBtn.addEventListener('click', closeBox);
      box.addEventListener('click', (e) => {
        if (e.target === box) closeBox();
      });
      document.addEventListener('keydown', (e) => {
        if (!box.classList.contains('open')) return;
        if (e.key === 'Escape') {
          closeBox();
        } else if (e.key === 'Tab') {
          e.preventDefault();
          closeBtn.focus();
        }
      });

      zoomables.forEach((el) => {
        el.addEventListener('click', () => {
          lastTrigger = el;
          boxImg.src = el.getAttribute('data-lightbox-src') || '';
          boxImg.alt = el.getAttribute('data-lightbox-caption') || 'Preview';
          boxImg.classList.toggle('is-light-sheet', el.getAttribute('data-lightbox-bg') === 'light');
          boxCap.textContent = el.getAttribute('data-lightbox-caption') || '';
          box.classList.add('open');
          closeBtn.focus();
        });
      });
    }

    /* ----------------------------------------------------------------------
       5. Copy-to-Clipboard Hex Tokens (with graceful fallback)
       ---------------------------------------------------------------------- */
    const copyBtns = document.querySelectorAll('[data-copy-hex]');
    if (copyBtns.length) {
      const toast = document.createElement('div');
      toast.className = 'copy-toast';
      toast.setAttribute('role', 'status');
      toast.setAttribute('aria-live', 'polite');
      document.body.appendChild(toast);

      let toastTimer = null;
      const showToast = (msg) => {
        toast.textContent = msg;
        toast.classList.add('is-visible');
        window.clearTimeout(toastTimer);
        toastTimer = window.setTimeout(() => {
          toast.classList.remove('is-visible');
        }, 1800);
      };

      const fallbackCopy = (text) => {
        const ta = document.createElement('textarea');
        ta.value = text;
        ta.setAttribute('readonly', '');
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        let ok = false;
        try {
          ok = document.execCommand('copy');
        } catch (_) {
          ok = false;
        }
        document.body.removeChild(ta);
        return ok;
      };

      copyBtns.forEach((btn) => {
        const labelEl = btn.querySelector('[data-copy-label]') || btn;
        const originalText = labelEl.textContent;
        let resetTimer = null;

        btn.addEventListener('click', () => {
          const val = btn.getAttribute('data-copy-hex') || '';
          const onSuccess = () => {
            btn.classList.add('is-copied');
            labelEl.textContent = 'Copied';
            showToast(`Copied ${val}`);
            window.clearTimeout(resetTimer);
            resetTimer = window.setTimeout(() => {
              btn.classList.remove('is-copied');
              labelEl.textContent = originalText;
            }, 1500);
          };

          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(val).then(onSuccess).catch(() => {
              if (fallbackCopy(val)) onSuccess();
              else showToast(`Copy: ${val}`);
            });
          } else if (fallbackCopy(val)) {
            onSuccess();
          } else {
            showToast(`Copy: ${val}`);
          }
        });
      });
    }
  });
})();
