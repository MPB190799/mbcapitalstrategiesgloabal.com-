/* mbg-nav.js — standalone navbar behaviour for pages that do NOT load main.js.
   Only menu toggle + dropdowns. No tracking, no consent, no other side effects.
   main.js binds the same elements itself, so this file bails out if it already ran. */
(function () {
  'use strict';
  function init() {
    var toggle = document.getElementById('navToggle');
    var menu = document.getElementById('navMenu');
    if (!toggle || !menu || toggle.hasAttribute('aria-controls') || window.__mbgNavBound) return;
    window.__mbgNavBound = true;

    function setMenu(open) {
      toggle.classList.toggle('active', open);
      menu.classList.toggle('active', open);
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
    }
    toggle.setAttribute('aria-controls', 'navMenu');
    toggle.setAttribute('aria-expanded', 'false');
    toggle.addEventListener('click', function () { setMenu(!menu.classList.contains('active')); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && menu.classList.contains('active')) { setMenu(false); toggle.focus(); }
    });
    menu.querySelectorAll('.nav-link:not(.dropdown-toggle)').forEach(function (a) {
      a.addEventListener('click', function () { setMenu(false); });
    });

    // Dropdowns: click toggles on touch devices and inside the off-canvas menu
    menu.querySelectorAll('.dropdown-toggle').forEach(function (btn) {
      btn.setAttribute('aria-haspopup', 'true');
      btn.setAttribute('aria-expanded', 'false');
      btn.addEventListener('click', function (e) {
        var touch = window.matchMedia('(hover: none)').matches;
        if (window.innerWidth <= 1199 || touch) {
          e.preventDefault();
          var li = btn.parentElement;
          var open = !li.classList.contains('active');
          menu.querySelectorAll('.dropdown.active').forEach(function (d) {
            if (d !== li) { d.classList.remove('active'); var b = d.querySelector('.dropdown-toggle'); if (b) b.setAttribute('aria-expanded', 'false'); }
          });
          li.classList.toggle('active', open);
          btn.setAttribute('aria-expanded', String(open));
        } else {
          e.preventDefault(); // "#"-Link: kein Sprung nach oben
        }
      });
    });
    document.addEventListener('click', function (e) {
      if (!menu.contains(e.target)) {
        menu.querySelectorAll('.dropdown.active').forEach(function (d) { d.classList.remove('active'); });
      }
    });

    // Scroll state (same class main.js uses)
    var nav = document.getElementById('navbar');
    if (nav) {
      var onScroll = function () { nav.classList.toggle('scrolled', window.scrollY > 20); };
      window.addEventListener('scroll', onScroll, { passive: true });
      onScroll();
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
;(function(){/* Partner-Klicks ohne Cookies, 29.12.2026 */var s=document.createElement('script');s.src='/js/klick.js';s.async=true;document.head.appendChild(s);}());
