'use strict';
const escapeHTML = value => String(value ?? '').replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
async function loadRecentReports() {
  const container = document.querySelector('#home-reports');
  try {
    const response = await fetch('/api/reports?kind=found', {headers:{'X-Demo-Role':'student'}});
    if (!response.ok) throw new Error('No se pudieron consultar los reportes.');
    const data = await response.json();
    const reports = data.items.filter(report => report.status === 'open').slice(0,3);
    if (!reports.length) {
      container.innerHTML = '<p class="loading-copy">Aún no hay objetos encontrados abiertos. <a href="/app?report=found">Publica el primero.</a></p>';
      return;
    }
    container.innerHTML = reports.map(report => `<a class="recent-report" href="/app?object=${encodeURIComponent(report.id)}"><span class="recent-category">${escapeHTML(report.category)}</span><h3>${escapeHTML(report.title)}</h3><span class="recent-place">${escapeHTML(report.location)}</span><span class="recent-symbol" aria-hidden="true">?</span></a>`).join('');
  } catch (error) {
    container.innerHTML = '<p class="loading-copy">No pudimos cargar los reportes. <a href="/app">Puedes intentar abrir el catálogo.</a></p>';
  }
}
loadRecentReports();
