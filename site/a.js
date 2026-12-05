// Cookie-free visit counting (self-hosted Umami). Skipped when the browser sends Global Privacy Control or Do Not Track.
(function () {
  if (navigator.globalPrivacyControl === true || navigator.doNotTrack === '1') return;
  var s = document.createElement('script');
  s.defer = true;
  s.src = 'https://stats.enthropicdata.com/script.js';
  s.setAttribute('data-website-id', '78e8e2b5-b885-4b1f-afef-d3fb450704fd');
  s.setAttribute('data-domains', 'ttmhj.com,www.ttmhj.com');
  s.setAttribute('data-exclude-search', 'true');
  s.setAttribute('data-exclude-hash', 'true');
  document.head.appendChild(s);
})();
