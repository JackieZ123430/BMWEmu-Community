// Run with Node and Playwright against a local BMWEmu instance.
// The browser intercepts settings writes so this test never changes the user's preferences.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');

const expected = {
  en: ['VM groups', 'New VM', 'Firmware sources'],
  pt: ['Grupos de VMs', 'Nova VM', 'Fontes de firmware'],
  es: ['Grupos de VM', 'Nueva VM', 'Fuentes de firmware'],
  fr: ['Groupes de VM', 'Nouvelle VM', 'Sources du firmware'],
  de: ['VM-Gruppen', 'Neue VM', 'Firmware-Quellen'],
  it: ['Gruppi VM', 'Nuova VM', 'Origini firmware'],
  tr: ['Sanal makine grupları', 'Yeni sanal makine', 'Yazılım kaynakları'],
  ru: ['Группы ВМ', 'Создать ВМ', 'Источники прошивки'],
  zh: ['虚拟机组', '新建虚拟机', '固件来源'],
  ja: ['仮想マシングループ', '仮想マシンを作成', 'ファームウェアの選択'],
};

async function check() {
  const browser = await chromium.launch({channel: process.env.BROWSER_CHANNEL || 'chrome'});
  try {
    const page = await browser.newPage({viewport: {width: 1500, height: 860}});
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    page.setDefaultTimeout(8000);
    let language = 'zh';
    await page.route('**/api/**', async route => {
      const request = route.request();
      const path = new URL(request.url()).pathname;
      if (request.method() !== 'GET') {
        if (path === '/api/settings') language = request.postDataJSON().ui_language;
        return route.fulfill({json: {ok: true}});
      }
      if (path !== '/api/state') return route.continue();
      const response = await route.fetch();
      const state = await response.json();
      state.settings.ui_language = language;
      return route.fulfill({response, json: state});
    });
    await page.goto('http://127.0.0.1:8765/#/catalog', {waitUntil: 'domcontentloaded'});
    await page.locator('.vmLabels').waitFor();
    const options = await page.locator('#ui-lang option').evaluateAll(nodes => nodes.map(n => n.value));
    assert.deepEqual(options.sort(), Object.keys(expected).sort());
    for (const [code, [groups, create, firmware]] of Object.entries(expected)) {
      await Promise.all([
        page.waitForEvent('domcontentloaded'),
        page.selectOption('#ui-lang', code),
      ]);
      await page.locator('.vmLabels').waitFor();
      assert.equal(await page.inputValue('#ui-lang'), code);
      assert.equal(await page.innerText('.bmFlow h1'), groups);
      assert.equal(await page.innerText('.sidebar [data-route=ambientes]'), groups);
      assert.equal(await page.innerText('.vmNavNew'), create);
      assert.equal(await page.innerText('.fwOpen'), firmware);
      const labels = await page.locator('.vmLabels span').allInnerTexts();
      assert.equal(labels.length, 6);
      if (code !== 'zh' && code !== 'ja') assert.doesNotMatch(labels.join(' '), /\p{Script=Han}/u);
      assert.ok(await page.getAttribute('.findCar input', 'placeholder'));
      assert.equal(await page.locator('aside.sidebar').count(), 1);
      assert.deepEqual(errors, []);
      console.log(code, groups, labels.join(' / '));
    }
  } finally {
    await browser.close();
  }
}

check().catch(error => { console.error(error); process.exitCode = 1; });
