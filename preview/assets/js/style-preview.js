(function () {
  'use strict';

  const fontSelect = document.getElementById('font-pair');
  const paletteSelect = document.getElementById('palette');
  const themeButton = document.getElementById('theme-toggle');
  const fonts = ['outfit', 'space', 'plex', 'mono'];
  const palettes = ['blue', 'warm'];
  const key = 'apteno-local-preview-style';

  try {
    const saved = JSON.parse(sessionStorage.getItem(key) || '{}');
    if (fonts.includes(saved.font)) fontSelect.value = saved.font;
    if (palettes.includes(saved.palette)) paletteSelect.value = saved.palette;
  } catch (_) { /* Storage is optional. */ }

  function render() {
    document.documentElement.dataset.font = fontSelect.value;
    document.documentElement.dataset.palette = paletteSelect.value;
    themeButton.disabled = paletteSelect.value === 'warm';
    themeButton.title = themeButton.disabled ? 'The warm palette is a light-mode sample.' : '';
    try {
      sessionStorage.setItem(key, JSON.stringify({font: fontSelect.value, palette: paletteSelect.value}));
    } catch (_) { /* Continue without storage. */ }
  }

  fontSelect.addEventListener('change', render);
  paletteSelect.addEventListener('change', render);
  render();
}());
