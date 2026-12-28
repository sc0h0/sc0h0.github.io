const byId = id => document.getElementById(id);
const source = byId('source');
const canvas = byId('canvas');
const diagram = byId('diagram');
const statusBox = byId('status');
const example = `flowchart TD
  A([Scott books a refundable hotel room])
  A --> B{Same room cheaper today?}
  B -->|Yes| C[Rebook it and cancel the old booking]
  B -->|No| D[Check again tomorrow]
  C --> E{Happy with the price?}
  E -->|No| D --> B
  E -->|Yes| F([See if there are flights])`;

mermaid.initialize({
  startOnLoad: false,
  securityLevel: 'strict',
  suppressErrorRendering: true,
  htmlLabels: false,
  theme: 'base',
  themeVariables: {
    primaryColor: '#eaf0ff', primaryTextColor: '#102760',
    primaryBorderColor: '#224ddb', lineColor: '#224ddb',
    secondaryColor: '#ffefbd', tertiaryColor: '#ffffff',
    edgeLabelBackground: '#ffffff', fontFamily: 'Arial, sans-serif'
  }
});

let revision = 0, timer, zoom = 1, ratio, url;
function resize() {
  if (diagram.hidden) return;
  const width = Math.min(canvas.clientWidth - 16, window.innerHeight * .65 * ratio, 850);
  diagram.width = Math.round(width * zoom);
  diagram.height = Math.round(width * zoom / ratio);
  canvas.scrollLeft = (canvas.scrollWidth - canvas.clientWidth) / 2;
  canvas.scrollTop = (canvas.scrollHeight - canvas.clientHeight) / 2;
}
window.addEventListener('resize', resize);
for (const button of document.querySelectorAll('#zoom button')) {
  button.onclick = () => {
    zoom = button.id === 'fit' ? 1 : Math.max(.25, Math.min(12, zoom * (button.id === 'plus' ? 1.3 : 1/1.3)));
    resize();
  };
}
function resetPreview() {
  if (url) URL.revokeObjectURL(url);
  url = null;
  diagram.hidden = true;
  diagram.removeAttribute('src');
  statusBox.className = '';
  statusBox.textContent = '';
}
function render() {
  const current = ++revision;
  clearTimeout(timer);
  resetPreview();
  const code = source.value.trim().replace(/^```(?:mermaid|mmd)?\s*\n([\s\S]*?)\n```$/i, '$1');
  if (!code) {
    statusBox.textContent = 'Your diagram will appear here.';
    return;
  }
  timer = setTimeout(async () => {
    try {
      const {svg} = await mermaid.render('drawing', code);
      if (current !== revision) return;
      // Display the output as an inert image, with no live links or handlers.
      const doc = new DOMParser().parseFromString(svg, 'image/svg+xml');
      const root = doc.documentElement;
      const box = root.viewBox.baseVal;
      ratio = box.width / box.height;
      if (!Number.isFinite(ratio) || ratio <= 0) throw Error('Unable to size this diagram.');
      root.style.removeProperty('max-width');
      root.setAttribute('width', box.width);
      root.setAttribute('height', box.height);
      url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(root)], {type:'image/svg+xml'}));
      diagram.src = url;
      await diagram.decode();
      if (current !== revision) return;
      zoom = 1;
      diagram.hidden = false;
      resize();
    } catch (error) {
      if (current !== revision) return;
      statusBox.className = 'error';
      statusBox.textContent = 'Check your Mermaid syntax.\n\n' + String(error.message || error).slice(0, 450);
    }
  }, 220);
}
function replace(value) {
  source.value = value;
  source.select();
  render();
}
byId('clear').onclick = () => replace('');
byId('example').onclick = () => replace(example);
source.oninput = render;
source.onpaste = () => { if (source.value === example) source.select(); };
source.onfocus = () => { if (source.value === example) source.select(); };
window.addEventListener('pagehide', () => {
  ++revision;
  clearTimeout(timer);
  source.value = '';
  resetPreview();
});
window.addEventListener('pageshow', () => {
  source.value = example;
  render();
});
