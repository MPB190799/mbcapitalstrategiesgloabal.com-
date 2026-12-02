/* ==========================================================================
   MB Capital Strategies — "Glow" Article Layer v1 (2026-12)
   - Ersetzt die uneinheitlichen Alt-Navigationen der Blog-Artikel durch einen
     einheitlichen Header im Stil der Startseite (inkl. Mobile-Menü)
   - Ergänzt einen Footer (Impressum/Datenschutz), wenn die Seite keinen hat
   - Lesefortschritt-Balken, Schriften-Fallback
   Identisch in beiden Repos (DE + EN); Sprache via <html lang>.
   Auf Artikeln mit /assets/js/nav(.min).js wird dessen #main-nav ebenfalls ersetzt.
   ========================================================================== */
(function () {
  'use strict';
  if (window.__mbGlow) return;
  window.__mbGlow = true;

  var isEN = (document.documentElement.lang || '').toLowerCase().indexOf('en') === 0;

  var CFG = isEN ? {
    home: '/',
    brand: 'MB <em>Capital Strategies</em> <span class="mbg-long">Global</span>',
    links: [
      ['/pages/blog.html', 'Research'],
      ['/pages/calculators.html', 'Calculators'],
      ['/pages/us-investors-buy-hard-asset-dividend-stocks.html', 'For US Investors', 1],
      ['/pages/glossary.html', 'Glossary', 1],
      ['/pages/about.html', 'About']
    ],
    cta: ['/pages/portfolio.html', 'My Real Portfolio'],
    lang: ['https://mbcapitalstrategies.com/', 'DE', 'Deutsche Version'],
    menu: 'Open menu',
    tagline: 'Independent research on cash flow from shipping, mining, energy and pipelines — from a real private-investor portfolio. Not investment advice.',
    cols: [
      ['Explore', [['/pages/blog.html', 'Research'], ['/pages/portfolio.html', 'Portfolio'], ['/pages/calculators.html', 'Calculators'], ['/pages/glossary.html', 'Glossary']]],
      ['Legal', [['/pages/imprint.html', 'Imprint'], ['/pages/privacy.html', 'Privacy'], ['/pages/disclaimer.html', 'Disclaimer'], ['/pages/affiliate-disclosure.html', 'Affiliate disclosure']]]
    ],
    bottom: 'Not investment advice. All information without guarantee.'
  } : {
    home: '/',
    brand: 'MB <em>Capital Strategies</em>',
    links: [
      ['/blog/', 'Analysen'],
      ['/depot-strategie/', 'Depot'],
      ['/shipping/', 'Shipping', 1],
      ['/mining-aktien/', 'Mining', 1],
      ['/rechner/', 'Rechner'],
      ['/insider/', 'Gratis-Insider'],
      ['/ueber-marco-bozem/', 'Über Marco', 1]
    ],
    cta: ['/newsletter/', 'Premium 5 € ✦'],
    lang: ['https://mbcapitalstrategiesglobal.com/', 'EN', 'English version'],
    menu: 'Menü öffnen',
    tagline: 'Unabhängige Analysen zu Cashflow aus Schifffahrt, Bergbau, Energie und Pipelines — aus einem echten Privatanleger-Depot. Keine Anlageberatung.',
    cols: [
      ['Entdecken', [['/blog/', 'Alle Analysen'], ['/depot-strategie/', 'Depot-Strategie'], ['/rechner/', 'Rechner'], ['/glossar/', 'Glossar'], ['/insider/', 'Gratis-Insider']]],
      ['Rechtliches', [['/impressum.html', 'Impressum'], ['/datenschutz.html', 'Datenschutz'], ['/affiliate-offenlegung.html', 'Affiliate-Offenlegung']]]
    ],
    bottom: 'Keine Anlageberatung. Alle Angaben ohne Gewähr.'
  };

  function el(html) {
    var t = document.createElement('template');
    t.innerHTML = html.trim();
    return t.content.firstElementChild;
  }
  function esc(s) { return String(s).replace(/"/g, '&quot;'); }

  /* ---------- Fonts sicherstellen (manche Alt-Vorlagen laden fonts.css nicht) ---------- */
  function ensureFonts() {
    if (document.querySelector('link[href*="/fonts/fonts.css"][rel="stylesheet"]')) return;
    var l = document.createElement('link');
    l.rel = 'stylesheet';
    l.href = '/fonts/fonts.css';
    document.head.appendChild(l);
  }

  /* ---------- Alte Site-Navigation finden ---------- */
  function findLegacyNav() {
    var h1 = document.querySelector('h1');
    var cands = document.querySelectorAll('body > nav, body > header, body > div > nav, body > div > header');
    for (var i = 0; i < cands.length; i++) {
      var c = cands[i];
      var cls = ((c.className || '') + ' ' + (c.id || '')).toLowerCase();
      if (/breadcrumb|related|footer|toc|article-header|page-header|hero/.test(cls)) continue;
      if (c.classList.contains('mbg-header')) continue;
      if (h1 && !(c.compareDocumentPosition(h1) & Node.DOCUMENT_POSITION_FOLLOWING)) continue;
      if (h1 && c.contains(h1)) continue;
      if (c.querySelectorAll('a').length < 2) continue;
      return c;
    }
    return null;
  }

  function buildHeader() {
    var path = location.pathname;
    var links = CFG.links.map(function (l) {
      var cur = (l[0] !== '/' && path.indexOf(l[0]) === 0) ? ' aria-current="page"' : '';
      return '<a href="' + esc(l[0]) + '"' + (l[2] ? ' class="mbg-opt"' : '') + cur + '>' + l[1] + '</a>';
    }).join('');
    return el(
      '<header class="mbg-header" role="banner">' +
        '<a class="mbg-logo" href="' + CFG.home + '" aria-label="MB Capital Strategies">' +
          '<img src="/Logo.webp" alt="" width="38" height="38" decoding="async">' +
          '<span>' + CFG.brand + '</span>' +
        '</a>' +
        '<nav class="mbg-links" id="mbg-links" aria-label="Navigation">' + links +
          '<a class="mbg-lang-m" href="' + esc(CFG.lang[0]) + '" hreflang="' + (isEN ? 'de' : 'en') + '">' + CFG.lang[2] + '</a>' +
          '<a class="mbg-menu-cta" href="' + esc(CFG.cta[0]) + '" data-cta="glow-menu">' + CFG.cta[1] + '</a>' +
        '</nav>' +
        '<div class="mbg-actions">' +
          '<a class="mbg-lang" href="' + esc(CFG.lang[0]) + '" title="' + esc(CFG.lang[2]) + '" hreflang="' + (isEN ? 'de' : 'en') + '">' + CFG.lang[1] + '</a>' +
          '<a class="mbg-cta" href="' + esc(CFG.cta[0]) + '" data-cta="glow-header">' + CFG.cta[1] + '</a>' +
          '<button class="mbg-burger" type="button" aria-label="' + esc(CFG.menu) + '" aria-expanded="false" aria-controls="mbg-links"><span></span><span></span><span></span></button>' +
        '</div>' +
      '</header>'
    );
  }

  function setupHeader() {
    if (document.querySelector('.mbg-header')) return;
    // DE-Standardseiten: nav.js hat (per DOMContentLoaded) bereits #main-nav eingesetzt
    var legacy = document.getElementById('main-nav') || findLegacyNav();
    var header = buildHeader();
    if (legacy) {
      legacy.parentNode.replaceChild(header, legacy);
    } else {
      document.body.insertBefore(header, document.body.firstChild);
    }
    var burger = header.querySelector('.mbg-burger');
    burger.addEventListener('click', function () {
      var open = header.classList.toggle('is-open');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && header.classList.contains('is-open')) {
        header.classList.remove('is-open');
        burger.setAttribute('aria-expanded', 'false');
        burger.focus();
      }
    });
    header.querySelectorAll('.mbg-links a').forEach(function (a) {
      a.addEventListener('click', function () { header.classList.remove('is-open'); });
    });
  }

  function setupFooter() {
    if (document.querySelector('footer, .site-footer, .mbg-footer')) return;
    var cols = CFG.cols.map(function (c) {
      return '<div><h4>' + c[0] + '</h4>' + c[1].map(function (l) {
        return '<a href="' + esc(l[0]) + '">' + l[1] + '</a>';
      }).join('') + '</div>';
    }).join('');
    var year = new Date().getFullYear();
    document.body.appendChild(el(
      '<footer class="mbg-footer">' +
        '<div class="mbg-footer-inner">' +
          '<div class="mbg-footer-brand">' +
            '<a class="mbg-logo" href="' + CFG.home + '"><img src="/Logo.webp" alt="" width="38" height="38" loading="lazy" decoding="async"><span>' + CFG.brand + '</span></a>' +
            '<p>' + CFG.tagline + '</p>' +
          '</div>' + cols +
        '</div>' +
        '<div class="mbg-footer-bottom"><span>&copy; ' + year + ' MB Capital Strategies &middot; Marco Bozem</span><span>' + CFG.bottom + '</span></div>' +
      '</footer>'
    ));
  }

  function setupProgress() {
    if (document.querySelector('.reading-progress, .mbg-progress, #reading-progress, .progress-bar')) return;
    var bar = el('<div class="mbg-progress" aria-hidden="true"></div>');
    document.body.appendChild(bar);
    var ticking = false;
    function update() {
      ticking = false;
      var max = document.documentElement.scrollHeight - window.innerHeight;
      bar.style.transform = 'scaleX(' + (max > 0 ? Math.min(1, window.scrollY / max) : 0) + ')';
    }
    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; requestAnimationFrame(update); }
    }, { passive: true });
    update();
  }

  function init() {
    try { ensureFonts(); } catch (e) {}
    // setTimeout: läuft garantiert NACH nav.js (beide hängen an DOMContentLoaded)
    setTimeout(function () { try { setupHeader(); } catch (e) {} }, 0);
    try { setupFooter(); } catch (e) {}
    try { setupProgress(); } catch (e) {}
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
