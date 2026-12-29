/* Partner-Klicks zaehlen, ohne Cookie und ohne Kennung (29.12.2026, Marco). Gesendet werden nur: Partner, Sprache, Seite.
   Automaten bleiben draussen: Sie folgen Links ohne Klick, ihr Klick ist nicht "isTrusted" oder der Browser meldet webdriver.
   Gegenstelle: Worker mb-go, POST /go/k (Flotte: scripts/kurzlink/worker.js). Beschreibung: Datenschutzerklaerung, Abschnitt Affiliate-Links. */
(function () {
  if (window.__mbKlick) return;
  window.__mbKlick = 1;
  var P = [
    ['investingpro_en', /^https?:\/\/([a-z0-9-]+\.)*investing-referral\.com\/mbcapitalglobal/i],
    ['investingpro_de', /^https?:\/\/([a-z0-9-]+\.)*investing-referral\.com/i],
    ['debitum', /^https?:\/\/debituminvestments\.pxf\.io/i],
    ['airalo', /^https?:\/\/([a-z0-9-]+\.)*airalo\.(com|pxf\.io)/i],
    ['captrader_de', /^https?:\/\/([a-z0-9-]+\.)*financeads\.net/i],
    ['scalable_de', /^https?:\/\/([a-z0-9-]+\.)*scalable\.capital\/(trading-aff|einladung)/i],
    ['trade_republic_de', /^https?:\/\/refnocode\.trade\.re/i],
    ['parqet', /^https?:\/\/([a-z0-9-]+\.)*parqet\.com\/\?ref=/i],
    ['wise', /^https?:\/\/([a-z0-9-]+\.)*wise\.com\/invite/i],
    ['coinbase', /^https?:\/\/([a-z0-9-]+\.)*coinbase\.com\/join/i],
    ['binance', /^https?:\/\/([a-z0-9-]+\.)*binance\.com\/\S*ref/i],
    ['amex', /^https?:\/\/([a-z0-9-]+\.)*americanexpress\.com\/\S*referral/i]
  ];
  var zuletzt = {};
  function klick(e) {
    if (!e.isTrusted || navigator.webdriver || (e.type === 'auxclick' && e.button !== 1)) return;
    if (navigator.globalPrivacyControl || navigator.doNotTrack === '1') return;
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a) return;
    for (var i = 0; i < P.length; i++) {
      if (!P[i][1].test(a.href)) continue;
      var p = P[i][0], t = Date.now();
      if (zuletzt[p] && t - zuletzt[p] < 30000) return;
      zuletzt[p] = t;
      try {
        fetch('https://mbcapitalstrategies.com/go/k', {
          method: 'POST', keepalive: true, credentials: 'omit',
          body: JSON.stringify({ p: p, s: location.hostname.indexOf('global') > -1 ? 'en' : 'de', a: location.pathname })
        }).catch(function () {});
      } catch (x) { /* der Link oeffnet sich immer, auch ohne Zaehlung */ }
      return;
    }
  }
  document.addEventListener('click', klick, true);
  document.addEventListener('auxclick', klick, true);
}());
