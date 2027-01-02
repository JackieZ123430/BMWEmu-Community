'use strict';

const one = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const repo = 'https://github.com/JackieZ123430/BMWEmu-Community';
const language = one('#lang');
const labels = all('[data-zh]').map(el => [el, el.textContent]);
let chinese = new URLSearchParams(location.search).get('lang') === 'zh';
const translate = (en, zh) => chinese ? zh : en;

const modules = [
  [
    ['CCC', 'ccc', 'CCC · E60', 'The E60 splits its home menu into four directions around the iDrive controller.', 'E60 的十字菜单围绕 iDrive 旋钮排列，四个方向对应四个功能区。'],
    ['CIC', 'cic', 'CIC High', 'CIC pairs a vertical menu with a rotary controller. In the simulator it can run alongside a 6WB or i8 cluster.', 'CIC 用旋钮操作纵向列表。在模拟器中可搭配 6WB 或 i8 仪表。'],
    ['ID4', 'id4', 'NBT Evo · ID4', 'The first NBT Evo interface keeps the list layout. Pair it with a 6WB or i8 cluster.', '早期 NBT Evo 延续列表式主菜单，可搭配 6WB 或 i8 仪表。'],
    ['ID5', 'id5-f15', 'NBT Evo · ID5', 'Turn the controller to move between tiles. The recording above pairs this X5 F15 interface with a G30 High cluster.', '转动旋钮，让焦点在立体卡片之间移动。首页实录将 X5 F15 的这套界面与 G30 High 仪表配对。'],
    ['ID6', 'id6', 'NBT Evo · ID6', 'Map, media and vehicle information share a tiled home screen. Compare the same input on five compatible clusters.', '地图、媒体和车辆信息并排显示。这套主机可搭配五款仪表，便于对比同一输入下的显示效果。'],
    ['ID7', 'id7', 'MGU · ID7', 'The Linux head unit runs in a virtual machine. This configuration uses the center display on its own.', 'Linux 车机运行在虚拟机中。当前配置单独显示中控画面。'],
    ['ID8', 'id8-xm', 'MGU22 · ID8', 'The G60 and XM environments can send a single set of driving inputs to both factory displays.', 'G60 与 XM 环境可以用同一组行车信号驱动两块原厂屏幕。'],
    ['iDrive X', 'idx-g70', 'iDrive X · G70', 'An x86-64 environment runs the Android head unit interface and its model-specific controls.', 'x86-64 环境运行 Android 车机界面及车型对应的控制服务。']
  ],
  [
    ['6WB', '6wb', '6WB', 'Switch from COMFORT to SPORT to see the dial layout change on the F-series cluster.', '从舒适模式切到运动模式，观察 F 系 6WB 仪表的表盘变化。'],
    ['G30 Mid', 'g30-mid', 'G30 Mid', 'Compare the G30 Mid and High layouts with the same NBT Evo ID5 or ID6 head unit.', '使用同一套 NBT Evo ID5 或 ID6 主机，对比 G30 中配与高配仪表布局。'],
    ['G30 High', 'g30-high', 'G30 High', 'Watch the gear readout and tachometer in the ID5 recording at the top of the page.', '在顶部 ID5 实录中观察挡位数字与转速表的联动。'],
    ['M5', 'm5', 'M5 · F90', 'The F90 cluster runs with NBT Evo ID5 or ID6. The cluster firmware draws the gauges.', 'F90 仪表可搭配 NBT Evo ID5 或 ID6，表盘由仪表固件绘制。'],
    ['i8', 'i8', 'BMW i8 · I12', 'The i8 replaces the conventional tachometer layout with a hybrid power display.', 'i8 的右侧表盘显示混合动力系统的功率信息。']
  ],
  [
    ['ID8 · G60 / XM', 'drive', 'RAM', 'On compatible ID8 systems, the Receiver Audio Module mixes indicator clicks, touch feedback and parking tones from your own 24 kHz PCM sound bank. The XM screen is a silent test capture.', '在兼容的 ID8 环境中，RAM 使用自备的 24 kHz PCM 音源混合转向灯声、触控反馈和泊车提示音。图为 XM 静音测试画面。']
  ]
];
let moduleIndex = 0;
const selection = [4, 0, 0];

function showVariant(index) {
  selection[moduleIndex] = index;
  const [, file, title, en, zh] = modules[moduleIndex][index];
  const screen = one('.screen');
  const img = screen.querySelector('img');
  const url = 'images/' + (moduleIndex === 2 ? '' : 'screen-') + file + '.png';
  if (img.getAttribute('src') !== url) img.src = url;
  img.alt = moduleIndex === 2 ? 'BMW XM · ID8' : title;
  screen.href = url;
  screen.setAttribute('aria-label', translate('Open full image · ', '查看原图 · ') + img.alt);
  one('#model').textContent = moduleIndex === 2 ? translate('RAM · Receiver Audio Module', 'RAM · 接收音频模块') : title;
  one('#detail').textContent = translate(en, zh);
  all('#variants button').forEach((el, i) => el.setAttribute('aria-pressed', i === index));
}
function showModule(index) {
  moduleIndex = index;
  all('[data-module]').forEach((el, i) => el.setAttribute('aria-pressed', i === index));
  one('#variants').replaceChildren(...modules[index].map(([label], i) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = label;
    button.onclick = () => showVariant(i);
    return button;
  }));
  showVariant(selection[index]);
}
all('[data-module]').forEach((button, i) => button.onclick = () => showModule(i));

const demo = one('#demo');
const box = one('.screens');
const toggle = one('#toggle');
const bar = one('.timeline span');
const small = matchMedia('(max-width:660px)');
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const canvas = one('canvas');
const ctx = canvas.getContext('2d');
const recordings = [
  ['id5-g30-high', 'g30-high', 'id5-f15', 'G30 High', 'NBT Evo ID5'],
  ['cic-6wb', '6wb', 'cic', '6WB', 'CIC High']
];
const dialog = one('dialog');
const cockpit = one('#cockpit');
let wantsPlayback = !reduced.matches;
let visible = true;
let frame;

// Both displays share a single decoder. Crop out the two-pixel divider on phones.
function render() {
  if (demo.readyState < 2) return;
  if (small.matches) {
    ctx.drawImage(demo, 0, 0, 746, 280, 0, 0, 746, 280);
    ctx.drawImage(demo, 748, 0, 746, 280, 0, 282, 746, 280);
  }
  box.classList.add('ready');
  bar.style.transform = 'scaleX(' + (demo.currentTime / demo.duration || 0) + ')';
}
function draw() {
  render();
  if (!demo.paused) frame = requestAnimationFrame(draw);
}
function setControls() {
  box.classList.toggle('playing', !demo.paused);
  toggle.querySelector('use').setAttribute('href', demo.paused ? '#play' : '#pause');
  toggle.setAttribute('aria-label', demo.paused ? translate('Play demo', '播放实录') : translate('Pause demo', '暂停实录'));
}
function syncPlayback() {
  if (visible && !document.hidden && !dialog.open && wantsPlayback) {
    demo.play().catch(setControls);
  } else {
    demo.pause();
  }
}
demo.addEventListener('playing', () => {
  cancelAnimationFrame(frame);
  setControls();
  draw();
});
demo.addEventListener('pause', () => {
  cancelAnimationFrame(frame);
  setControls();
});
demo.addEventListener('loadeddata', render);
demo.addEventListener('error', () => {
  box.classList.remove('ready');
  setControls();
});
small.addEventListener('change', render);
document.addEventListener('visibilitychange', syncPlayback);
new IntersectionObserver(([entry]) => {
  visible = entry.isIntersecting;
  syncPlayback();
}).observe(box);
toggle.onclick = () => {
  wantsPlayback = demo.paused;
  if (demo.error) window.open(demo.src, '_blank', 'noopener');
  else syncPlayback();
};
all('[data-pair]').forEach((button, i) => {
  button.onclick = () => {
    if (button.getAttribute('aria-pressed') === 'true') return;
    const [video, left, right, leftName, rightName] = recordings[i];
    all('[data-pair]').forEach(el => el.setAttribute('aria-pressed', el === button));
    box.classList.remove('ready');
    bar.style.transform = 'scaleX(0)';
    all('.stills img').forEach((img, pos) => {
      img.src = 'images/screen-' + (pos ? right : left) + '.png';
      img.alt = pos ? rightName : leftName;
    });
    demo.src = 'video/' + video + '.mp4';
    demo.setAttribute('aria-label', leftName + ' + ' + rightName);
    syncPlayback();
  };
});
one('.full').onclick = () => {
  dialog.showModal();
  syncPlayback();
  cockpit.play().catch(() => {});
};
one('#dismiss').onclick = () => dialog.close();
dialog.onclick = event => { if (event.target === dialog) dialog.close(); };
dialog.addEventListener('close', () => {
  cockpit.pause();
  syncPlayback();
});

function localize() {
  document.documentElement.lang = chinese ? 'zh-CN' : 'en';
  document.title = translate('BMWEmu · BMW iDrive and instrument cluster simulator', 'BMWEmu · 宝马车机与原厂仪表模拟器');
  labels.forEach(([el, en]) => el.textContent = translate(en, el.dataset.zh));
  language.href = translate('?lang=zh', '?lang=en') + location.hash;
  language.hreflang = translate('zh-CN', 'en');
  const target = language.querySelector('span');
  target.lang = language.hreflang;
  target.textContent = translate('中文', 'English');
  const guide = repo + (chinese ? '/blob/main/README.zh-CN.md#' : '#');
  all('[data-guide]').forEach(a => a.href = guide + translate('quick-start', '快速开始'));
  one('[data-beam]').href = guide + translate('connect-beamng', '连接-beamng');
  one('[data-hardware]').href = guide + translate('emulated-hardware', '模拟了哪些硬件');
  one('nav').setAttribute('aria-label', translate('Primary', '主导航'));
  one('.pairs').setAttribute('aria-label', translate('Screen pair', '双屏组合'));
  one('#variants').setAttribute('aria-label', translate('Models', '型号'));
  one('#dismiss').setAttribute('aria-label', translate('Close', '关闭'));
  showModule(moduleIndex);
  setControls();
}
language.onclick = event => {
  if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  chinese = !chinese;
  const url = new URL(location.href);
  url.searchParams.set('lang', chinese ? 'zh' : 'en');
  history.replaceState(null, '', url);
  localize();
};
const sections = all('nav a');
function highlightSection() {
  let current = 0;
  sections.forEach((link, i) => {
    if (one(link.hash).getBoundingClientRect().top <= 130) current = i;
  });
  if (innerHeight + scrollY >= document.documentElement.scrollHeight - 2) current = sections.length - 1;
  sections.forEach((link, i) => link.classList.toggle('current', current === i));
}
window.addEventListener('scroll', highlightSection, {passive: true});
function revealLicense() {
  if (location.hash === '#license') one('#license').open = true;
}
window.addEventListener('hashchange', revealLicense);
revealLicense();
highlightSection();
localize();
render();
syncPlayback();
