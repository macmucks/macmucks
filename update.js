const fs = require('fs');
(async () => {
const h = await (await fetch('https://github.com/users/macmucks/contributions')).text();
const tags = h.match(/<td [^>]*ContributionCalendar-day[^>]*>/g) || [];
const days = tags.map(t => [(t.match(/data-date="([^"]+)"/) || [])[1], +((t.match(/data-level="(\d)"/) || [])[1] || 0)]).filter(d => d[0]).sort((a, b) => (a[0] < b[0] ? -1 : 1));
if (!days.length) { console.log('no data'); return; }
const s = 15, cols = Math.ceil(days.length / 7), W = cols * s, H = 7 * s;
const colors = ['', '#196c2e', '#26a641', '#39d353', '#56e56b'];
let r = '';
days.forEach((d, i) => { if (d[1] > 0) r += '<rect x="' + (Math.floor(i / 7) * s) + '" y="' + ((i % 7) * s) + '" width="12" height="12" rx="3" fill="' + colors[d[1]] + '"/>'; });
const svg = '<svg xmlns="http://www.w3.org/2000/svg" width="' + (W + 20) + '" height="' + (H + 20) + '" viewBox="-10 -10 ' + (W + 20) + ' ' + (H + 20) + '"><defs><pattern id="p" width="15" height="15" patternUnits="userSpaceOnUse"><rect width="12" height="12" rx="3" fill="#1b2029"/></pattern></defs><rect x="-10" y="-10" width="' + (W + 20) + '" height="' + (H + 20) + '" fill="#0d1117"/><rect width="' + W + '" height="' + H + '" fill="url(#p)"/>' + r + '</svg>';
fs.writeFileSync('contributions.svg', svg);
})();
