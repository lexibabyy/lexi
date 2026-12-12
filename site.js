{
  const grid = document.getElementById('grid');
  if (grid) {
    const chips = [...document.querySelectorAll('.chip')];
    const cards = [...grid.querySelectorAll('.card')];
    const apply = f => {
      if (!chips.some(c => c.dataset.f === f)) f = 'all';
      chips.forEach(c => c.classList.toggle('on', c.dataset.f === f));
      cards.forEach(c => { c.hidden = !(f === 'all' || c.dataset.cat === f || (f === 'gifts' && c.dataset.gift === '1')); });
    };
    chips.forEach(c => c.addEventListener('click', () => { apply(c.dataset.f); history.replaceState(null, '', '#' + c.dataset.f); }));
    const fromHash = () => { const h = location.hash.slice(1); apply(h || 'all'); if (h && h !== 'all') document.getElementById('all').scrollIntoView(); };
    window.addEventListener('hashchange', fromHash);
    fromHash();
  }
  const gal = document.querySelector('.gal');
  if (gal) {
    const step = d => gal.scrollBy({ left: d * gal.clientWidth, behavior: 'smooth' });
    document.querySelector('.prev')?.addEventListener('click', () => step(-1));
    document.querySelector('.next')?.addEventListener('click', () => step(1));
    document.addEventListener('keydown', e => { if (e.key === 'ArrowLeft') step(-1); if (e.key === 'ArrowRight') step(1); });
  }
}
