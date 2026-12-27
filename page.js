const $ = selector => document.querySelector(selector);
const menu = $('.menu');
function setMenu(open) {
  menu.setAttribute('aria-expanded', open);
  $('#nav').classList.toggle('open', open);
}
menu.onclick = () => setMenu(menu.getAttribute('aria-expanded') !== 'true');
document.addEventListener('click', event => {
  if (!menu.contains(event.target)) setMenu(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && $('#nav').classList.contains('open')) {
    setMenu(false);
    menu.focus();
  }
});

const viewer = $('#viewer'), dialog = $('dialog'), expand = $('#expand-btn');
const parent = viewer.parentNode;
$('#toggle').onclick = function () {
  const show = this.getAttribute('aria-checked') !== 'true';
  this.setAttribute('aria-checked', show);
  $('.boxes').hidden = !show;
  $('#count').textContent = show ? '3 objects' : 'Original frame';
};
expand.onclick = () => {
  if (dialog.open) return dialog.close();
  dialog.append(viewer);
  expand.setAttribute('aria-label', 'Close preview');
  expand.innerHTML = '<svg viewBox="0 0 24 24"><path d="m5 5 14 14M19 5 5 19"/></svg>';
  dialog.showModal();
};
dialog.onclick = event => { if (event.target === dialog) dialog.close(); };
dialog.onclose = () => {
  parent.append(viewer);
  expand.setAttribute('aria-label', 'Expand preview');
  expand.innerHTML = '<svg><use href="#expand"/></svg>';
  expand.focus({preventScroll:true});
};

const examples = document.querySelectorAll('.example');
document.querySelectorAll('.steps details').forEach((step, i) => {
  step.ontoggle = () => {
    if (!step.open) return;
    examples.forEach((example, j) => { example.hidden = i !== j; });
  };
});
const commands = $('code'), tip = $('#tip'), copy = $('#copy');
const posix = commands.textContent, posixTip = tip.textContent;
const systems = document.querySelectorAll('.tabs [aria-pressed]');
let timer;
function resetCopy() {
  clearTimeout(timer);
  copy.textContent = 'Copy';
  $('#feedback').textContent = '';
}
systems.forEach((tab, i) => tab.onclick = () => {
  systems.forEach(item => item.setAttribute('aria-pressed', item === tab));
  commands.textContent = i ? '.\\start_windows.bat' : posix;
  tip.textContent = i ? 'Run in PowerShell on Windows 10 or 11. The Windows launcher also opens a temporary HTTPS camera tunnel. Use the Python launcher for local-only access.' : posixTip;
  resetCopy();
});
copy.onclick = async () => {
  resetCopy();
  try {
    await navigator.clipboard.writeText(commands.textContent);
    copy.textContent = 'Copied';
    $('#feedback').textContent = 'Setup commands copied.';
  } catch {
    const range = document.createRange();
    range.selectNodeContents(commands);
    const selection = getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    $('#feedback').textContent = 'Commands selected. Use your device’s Copy command.';
  }
  timer = setTimeout(resetCopy, 3500);
};
