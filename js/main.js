/* ============================================
   MB Capital Strategies Global
   Main JavaScript
   ============================================ */

/* ── Microsoft Clarity — GDPR/DSGVO consent-gated (Way A, Marco 10.07.2026) ──
   Clarity is a session recorder (cookies + recording) → requires active consent.
   Init runs immediately but with consent=false (no tracking until user accepts).
   After accept: clarity('consent', true) — only then does recording start.
   Project ID: xka8c2u3sg (mbcapitalstrategiesglobal.com / EN-Site)
   Consent key: 'cookie_consent' === 'accepted' (same key used by cookieAccept handler below)
────────────────────────────────────────────────────────────────────────── */
(function(){
  var _enConsent = localStorage.getItem('cookie_consent');
  /* CWV-Fix 2026-07-13 web-design-agent: defer actual Clarity tag fetch+execute to
     window 'load' (was blocking main thread immediately on script start, competing
     with LCP paint — see index.html inline handler for full rationale). Consent
     queue stub stays instant/free, dedup guard unchanged. */
  (function(c,l,a,r,i){
    c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};
    function loadClarityTag(){
      try { if (localStorage.getItem('cookie_consent') !== 'accepted') return; } catch(e) { return; } /* DSGVO 03.12.2026: Clarity erst nach Einwilligung laden */
      if (l.querySelector('script[src*="clarity.ms/tag"]')) return;
      var t=l.createElement(r);t.async=1;t.src='https://www.clarity.ms/tag/'+i;
      var y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    }
    if (document.readyState === 'complete') {
      loadClarityTag();
    } else {
      window.addEventListener('load', loadClarityTag);
    }
  })(window,document,'clarity','script','xka8c2u3sg');
  /* Set consent state on load — blocks tracking before user decision */
  if (_enConsent === 'accepted') {
    window.clarity('consent', true);
  } else {
    window.clarity('consent', false);
  }
})();

/* Premium Polish: soft corner glows on every non-luxe-v3 sub-page.
   Font-Guard 2026-06-12: Cormorant Garamond injection removed — brand font is Outfit (design-style-guide.md).
   Cormorant was never used in css/style.css body rules, causing ~200ms wasted font-parse per sub-page. */
(function(){
  /* Font guard: ensure brand fonts Outfit + IBM Plex Mono are loaded if missing (sub-pages without preload in <head>) */
  /* BUG FIX 13.07.2026: guard missed self-hosted /fonts/fonts.css (DSGVO self-hosted-fonts policy) —
     re-fetched Outfit AGAIN from Google's CDN on every self-hosted page, causing a second font-swap
     reflow (CLS) on top of the self-hosted @font-face swap + an unauthorized Google-CDN request the
     self-hosted policy exists to avoid. Mirror of the DE nav.js fix (same root-cause, same file role). */
  if (!document.querySelector('link[href*="Outfit"]') && !document.querySelector('link[href*="fonts.css"]')) {
    var f = document.createElement('link');
    f.rel = 'stylesheet';
    f.href = 'https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700;800&family=IBM+Plex+Mono:wght@400;500&display=optional';
    document.head.appendChild(f);
  }
  if (!document.documentElement.hasAttribute('data-luxe-v3') && !document.getElementById('mbcs-premium-polish')) {
    var s = document.createElement('style');
    s.id = 'mbcs-premium-polish';
    s.textContent = '.mbcs-corner-glow{position:fixed;pointer-events:none;z-index:1;opacity:.55;will-change:transform}.mbcs-corner-glow.top-right{top:-160px;right:-160px;width:520px;height:520px;background:radial-gradient(circle,rgba(212,175,55,.18),rgba(212,175,55,0) 65%);filter:blur(8px)}.mbcs-corner-glow.bottom-left{bottom:-200px;left:-200px;width:600px;height:600px;background:radial-gradient(circle,rgba(212,175,55,.12),rgba(212,175,55,0) 60%);filter:blur(10px);animation:mbcsAuroraDrift 22s ease-in-out infinite alternate}@keyframes mbcsAuroraDrift{0%{transform:translate(0,0)}100%{transform:translate(80px,-60px)}}.mbcs-mini-compass{position:fixed;right:24px;bottom:24px;width:64px;height:64px;z-index:2;opacity:.18;pointer-events:none;transition:opacity .4s ease}.mbcs-mini-compass:hover{opacity:.42}.mbcs-mini-compass svg{width:100%;height:100%;animation:mbcsCompassSpin 60s linear infinite}@keyframes mbcsCompassSpin{from{transform:rotate(0)}to{transform:rotate(360deg)}}@media(max-width:640px){.mbcs-mini-compass{display:none}}@media(prefers-reduced-motion:reduce){.mbcs-corner-glow,.mbcs-mini-compass svg{animation:none}}';
    document.head.appendChild(s);
    document.addEventListener('DOMContentLoaded', function(){
      var a=document.createElement('div');a.className='mbcs-corner-glow top-right';
      var b=document.createElement('div');b.className='mbcs-corner-glow bottom-left';
      document.body.appendChild(a);document.body.appendChild(b);
      var c=document.createElement('div');c.className='mbcs-mini-compass';c.setAttribute('aria-hidden','true');
      c.innerHTML='<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><circle cx="50" cy="50" r="46" fill="none" stroke="#d4af37" stroke-width="1" opacity=".7"/><circle cx="50" cy="50" r="38" fill="none" stroke="#d4af37" stroke-width=".5" opacity=".4"/><polygon points="50,8 54,50 50,58 46,50" fill="#d4af37" opacity=".9"/><polygon points="92,50 50,46 42,50 50,54" fill="#d4af37" opacity=".55"/><polygon points="50,92 46,50 50,42 54,50" fill="#d4af37" opacity=".55"/><polygon points="8,50 50,46 58,50 50,54" fill="#d4af37" opacity=".55"/><circle cx="50" cy="50" r="3.5" fill="#d4af37"/></svg>';
      document.body.appendChild(c);
    });
  }
})();

document.addEventListener('DOMContentLoaded', () => {

    // === Background Effects (Gold Waves + Aurora Orbs) ===
    if (!document.querySelector('.bg-lines')) {
        var orbs = document.createElement('div');
        orbs.className = 'bg-lines';
        orbs.innerHTML = '<span></span><span></span><span></span><span></span><span></span><span></span>';
        document.body.insertBefore(orbs, document.body.firstChild);
    }
    if (!document.querySelector('.bg-wave')) {
        var wave = document.createElement('div');
        wave.className = 'bg-wave';
        wave.innerHTML =
            '<svg viewBox="0 0 2400 1200" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">' +
            '<path d="M0,600 C200,300 400,900 600,600 C800,300 1000,900 1200,600 C1400,300 1600,900 1800,600 C2000,300 2200,900 2400,600" fill="none" stroke="url(#ewg1)" stroke-width="1.5" opacity=".7"/>' +
            '<path d="M0,500 C200,250 400,750 600,500 C800,250 1000,750 1200,500 C1400,250 1600,750 1800,500 C2000,250 2200,750 2400,500" fill="none" stroke="url(#ewg1)" stroke-width="1" opacity=".3"/>' +
            '<defs><linearGradient id="ewg1" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="#d4af37" stop-opacity="0"/><stop offset="30%" stop-color="#d4af37" stop-opacity=".6"/><stop offset="50%" stop-color="#f0d060" stop-opacity="1"/><stop offset="70%" stop-color="#d4af37" stop-opacity=".6"/><stop offset="100%" stop-color="#d4af37" stop-opacity="0"/></linearGradient></defs>' +
            '</svg>' +
            '<svg viewBox="0 0 2400 1200" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">' +
            '<path d="M0,700 C250,400 500,1000 750,700 C1000,400 1250,1000 1500,700 C1750,400 2000,1000 2250,700 C2400,550 2400,700 2400,700" fill="none" stroke="url(#ewg2)" stroke-width="1.2" opacity=".6"/>' +
            '<defs><linearGradient id="ewg2" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="#e8c95a" stop-opacity="0"/><stop offset="40%" stop-color="#d4af37" stop-opacity=".8"/><stop offset="60%" stop-color="#f0d060" stop-opacity=".8"/><stop offset="100%" stop-color="#d4af37" stop-opacity="0"/></linearGradient></defs>' +
            '</svg>';
        document.body.insertBefore(wave, document.body.firstChild);
    }

    // === Navbar Scroll Effect ===
    const navbar = document.getElementById('navbar');
    let lastScroll = 0;

    let scrollTicking = false;
    window.addEventListener('scroll', () => {
        if (!scrollTicking) {
            window.requestAnimationFrame(() => {
                const currentScroll = window.scrollY;
                if (navbar) {
                    navbar.classList.toggle('scrolled', currentScroll > 50);
                }
                lastScroll = currentScroll;
                scrollTicking = false;
            });
            scrollTicking = true;
        }
    });

    // === Mobile Navigation ===
    const navToggle = document.getElementById('navToggle');
    const navMenu = document.getElementById('navMenu');

    if (navToggle && navMenu) {
        const setMenu = open => {
            navToggle.classList.toggle('active', open);
            navMenu.classList.toggle('active', open);
            navToggle.setAttribute('aria-expanded', String(open));
            navToggle.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
            document.body.style.overflow = open ? 'hidden' : '';
        };
        navToggle.setAttribute('aria-controls', 'navMenu');
        navToggle.setAttribute('aria-expanded', 'false');
        navToggle.addEventListener('click', () => setMenu(!navMenu.classList.contains('active')));

        // Close menu on link click
        navMenu.querySelectorAll('.nav-link:not(.dropdown-toggle)').forEach(link => {
            link.addEventListener('click', () => setMenu(false));
        });
        document.addEventListener('keydown', event => {
            if (event.key === 'Escape' && navMenu.classList.contains('active')) {
                setMenu(false);
                navToggle.focus();
            }
        });

        // Mobile + tablet/touch dropdown toggle
        // UX-Fix 2026-07-25 web-design-agent: Clarity flagged 60% DeadClickCount on
        // /pages/high-yield.html — root cause: nav dropdowns ("Portfolio Strategy",
        // "Sectors", "Best-of 2026") only worked via CSS :hover above the 768px
        // hamburger breakpoint. Touch devices without a mouse (most tablets, e.g.
        // iPad portrait ~810-834px width) have no :hover, so tapping the href="#"
        // toggle did nothing but jump-scroll to page top — a textbook dead click.
        // Fix: detect touch capability (matchMedia hover:none), not just viewport
        // width, so the click-to-toggle behavior also covers tablets. Desktop mouse
        // users are unaffected (hover still works, unchanged CSS/JS path there).
        navMenu.querySelectorAll('.dropdown-toggle').forEach(toggle => {
            toggle.addEventListener('click', (e) => {
                // UX-Fix 2026-07-27 web-design-agent: the 07-25 fix covered touch/tablet
                // dead clicks but explicitly left desktop-mouse clicks unprevented.
                // href="#" with no default-prevention means a mouse user who CLICKS
                // (not just hovers) "Portfolio Strategy"/"Sectors"/"Best-of 2026" gets a
                // silent jump-to-top scroll — a dead click by definition (visible nothing
                // happens vs. the expected "go to a Sectors page"). Clarity DeadClickCount
                // hits this on best-high-yield.html (20%) and water-etfs.html (33%), where
                // GA4 shows desktop sessions (19) far outnumber mobile (3) on the EN site
                // — i.e. most affected users are exactly the desktop-hover cohort this
                // gap left unprotected. Fix: always preventDefault() on this link; the
                // CSS :hover reveal for mouse users is completely unchanged, so desktop
                // dropdown navigation behaves identically — the only difference is the
                // click no longer silently discards scroll position.
                e.preventDefault();
                var isTouch = window.matchMedia('(hover: none)').matches;
                if (window.innerWidth <= 768 || isTouch) {
                    var dropdown = toggle.closest('.dropdown');
                    if (dropdown) dropdown.classList.toggle('active');
                }
            });
        });
    }

    // === FAQ Accordion ===
    document.querySelectorAll('.faq-question').forEach(question => {
        question.addEventListener('click', () => {
            const item = question.closest('.faq-item');
            const isActive = item.classList.contains('active');

            // Close all
            document.querySelectorAll('.faq-item').forEach(i => i.classList.remove('active'));

            // Toggle clicked
            if (!isActive) {
                item.classList.add('active');
            }
        });
    });

    // === Scroll Animations ===
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -40px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    // Animate cards, section headers
    document.querySelectorAll(
        '.glass-card, .section-header, .about-philosophy, .hero-stats, .hero-cta'
    ).forEach(el => {
        el.classList.add('animate-on-scroll');
        observer.observe(el);
    });

    // Scroll Reveal for .sr elements (bento homepage)
    document.querySelectorAll('.sr').forEach(el => observer.observe(el));

    // === Newsletter Form ===
    const newsletterForm = document.getElementById('newsletterForm');
    if (newsletterForm) {
        newsletterForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const input = newsletterForm.querySelector('.form-input');
            if (input && input.value) {
                const btn = newsletterForm.querySelector('.btn');
                if (btn) {
                    btn.textContent = 'Subscribed!';
                    btn.style.background = '#28a745';
                    input.value = '';
                    setTimeout(() => {
                        btn.textContent = 'Subscribe Free';
                        btn.style.background = '';
                    }, 3000);
                }
            }
        });
    }

    // === Smooth scroll for anchor links ===
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', (e) => {
            const target = document.querySelector(anchor.getAttribute('href'));
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    });

    // === Cookie Consent Banner ===
    // CMP-Stacking-Guard v4 (seo-agent 2026-08-09 fix, escalation 2026-08-07):
    // v3 assumed "ins.adsbygoogle present → Google Funding Choices handles consent" and
    // suppressed our own banner on every AdSense page. LIVE-VERIFIED FALSE (07.08.2026,
    // fresh-visitor test on blog/agnc-investment-analysis-2026.html): no banner, no Funding
    // Choices dialog, no __tcfapi in DOM at all — on top of that the adsbygoogle.js LOADER
    // itself is commented out site-wide pending EN AdSense re-approval (see head of this
    // file's <script> block / per-page comment "AdSense loader disabled"), so Funding
    // Choices can never even initialize. The ins-tag heuristic detected markup, not an
    // active CMP. v4 fix: never assume — always run the real __tcfapi-based detection
    // below; it already falls back to showing our own banner whenever no live CMP answers.
    const cookieBanner = document.getElementById('cookieBanner');
    if (cookieBanner && !localStorage.getItem('cookie_consent')) {
        {
            let cmpCheckAttempts = 0;
            const cmpMaxAttempts = 15; // 15 × 100ms = 1.5s
            function checkCmpAndMaybeShowBanner() {
                cmpCheckAttempts++;
                if (typeof window.__tcfapi === 'function') {
                    window.__tcfapi('addEventListener', 2, function(tcData, success) {
                        if (success && (tcData.eventStatus === 'useractioncomplete' ||
                                        tcData.eventStatus === 'tcloaded')) {
                            if (!localStorage.getItem('cookie_consent')) cookieBanner.classList.add('show');
                        }
                    });
                    return;
                }
                if (cmpCheckAttempts < cmpMaxAttempts) {
                    setTimeout(checkCmpAndMaybeShowBanner, 100);
                    return;
                }
                // No external CMP found → show own banner
                if (!localStorage.getItem('cookie_consent')) cookieBanner.classList.add('show');
            }
            setTimeout(checkCmpAndMaybeShowBanner, 300);
        }
    }

    const cookieAccept = document.getElementById('cookieAccept');
    const cookieReject = document.getElementById('cookieReject');

    if (cookieAccept) {
        cookieAccept.addEventListener('click', () => {
            localStorage.setItem('cookie_consent', 'accepted'),window.mbLoadGA&&window.mbLoadGA();
            // Grant GA4 Consent Mode v2 — gives full (non-cookieless) analytics data
            if (window.gtag) {
                window.gtag('consent', 'update', {
                    'ad_storage': 'granted',
                    'analytics_storage': 'granted',
                    'ad_user_data': 'granted',
                    'ad_personalization': 'granted'
                });
            }
            // Clarity: consent granted → unlock session recording
            if (window.clarity) { window.clarity('consent', true); }
            if (cookieBanner) cookieBanner.classList.remove('show');
        });
    }

    if (cookieReject) {
        cookieReject.addEventListener('click', () => {
            localStorage.setItem('cookie_consent', 'rejected');
            // Clarity: stays denied (clarity('consent', false) already set at load)
            if (cookieBanner) cookieBanner.classList.remove('show');
            // Disable GA4 if rejected
            window['ga-disable-G-FSW7J7QYL8'] = true;
        });
    }

    // Block GA4 if previously rejected
    if (localStorage.getItem('cookie_consent') === 'rejected') {
        window['ga-disable-G-FSW7J7QYL8'] = true;
    }

    // === Reading Progress Bar ===
    const articleContent = document.querySelector('.page-content') || document.querySelector('.blog-post-content') || document.querySelector('article');
    if (articleContent) {
        const progressBar = document.createElement('div');
        progressBar.className = 'reading-progress';
        progressBar.style.width = '0%';
        document.body.prepend(progressBar);

        window.addEventListener('scroll', () => {
            const rect = articleContent.getBoundingClientRect();
            const totalHeight = articleContent.offsetHeight;
            const scrolled = Math.max(0, -rect.top);
            const progress = Math.min(100, (scrolled / (totalHeight - window.innerHeight)) * 100);
            progressBar.style.width = progress + '%';
        }, { passive: true });
    }

    // === Back to Top Button ===
    const backToTop = document.createElement('button');
    backToTop.className = 'back-to-top';
    backToTop.innerHTML = '↑';
    backToTop.setAttribute('aria-label', 'Back to top');
    document.body.appendChild(backToTop);

    window.addEventListener('scroll', () => {
        if (window.scrollY > 400) {
            backToTop.classList.add('visible');
        } else {
            backToTop.classList.remove('visible');
        }
    }, { passive: true });

    backToTop.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });

    // === GA4 Affiliate Click Tracking ===
    // Delegierter Listener (statt einmaligem forEach bei DOMContentLoaded) — gtag laedt async
    // und ist beim DOMContentLoaded fast nie schon vorhanden. Die typeof-gtag-Pruefung wandert
    // deshalb vom Bindungs- zum Klick-Zeitpunkt (Vorbild: DE assets/js/nav.js Zeile ~769).
    document.addEventListener('click', function(e) {
        var link = e.target.closest('a[rel*="sponsored"]');
        if (link && typeof gtag === 'function') {
            gtag('event', 'affiliate_click', {
                event_category: 'monetization',
                event_label: link.hostname || link.href,
                page: window.location.pathname
            });
        }
    });

    // === GA4 Scroll Depth Tracking (25%, 50%, 75%, 90%) ===
    var scrollMarkers = {25: false, 50: false, 75: false, 90: false};
    window.addEventListener('scroll', function() {
        if (typeof gtag !== 'function') return;
        var scrollHeight = document.body.scrollHeight - window.innerHeight;
        if (scrollHeight <= 0) return;
        var pct = Math.round((window.scrollY / scrollHeight) * 100);
        [25, 50, 75, 90].forEach(function(m) {
            if (pct >= m && !scrollMarkers[m]) {
                scrollMarkers[m] = true;
                gtag('event', 'scroll_depth', {
                    event_category: 'engagement',
                    event_label: m + '%'
                });
            }
        });
    }, { passive: true });

});
;(function(){/* Partner-Klicks ohne Cookies, 29.12.2026 */var s=document.createElement('script');s.src='/js/klick.js';s.async=true;document.head.appendChild(s);}());
