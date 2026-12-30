/* InvestingPro: aktuelle Rabatt-Phase an EINER Stelle (29.12.2026).
   Quelle der Daten: offizieller Partnerfahrplan Q4. Neue Phase: PHASEN hier UND in der DE-Seite ergaenzen (assets/js/investingpro-aktion.js).
   Ausserhalb jeder Phase bleibt ueberall der dauerhafte 15-%-Text stehen. */
(function () {
  var PHASEN = [
    { name: 'New Year Sale', rabatt: 'up to 55%', bisText: 'January 28, 2027', von: '2026-12-17T18:00:00Z', bis: '2027-01-28T23:59:59Z' }
  ];
  var jetzt = Date.now();
  var p = PHASEN.filter(function (x) { return jetzt >= Date.parse(x.von) && jetzt <= Date.parse(x.bis); })[0];
  if (!p) return;
  function alle(s, f) { Array.prototype.forEach.call(document.querySelectorAll(s), f); }
  function start() {
    alle('[data-ip]', function (e) { var w = p[e.getAttribute('data-ip')]; if (w) e.textContent = w; });
    alle('.ip-sale,.ipro-hinweis', function (e) { e.style.display = ''; });
    alle('.ip-evergreen', function (e) { e.style.display = 'none'; });
    alle('a[href*="investing-referral.com"]', function (a) {
      if (a.closest('.ip-sale')) return;
      var k = a.childNodes;
      for (var i = 0; i < k.length; i++) {
        if (k[i].nodeType !== 3) continue;
        k[i].nodeValue = k[i].nodeValue.replace(/with 15% discount/i, 'with ' + p.rabatt + ' off until ' + p.bisText);
      }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
}());
