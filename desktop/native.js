(() => {
  'use strict';
  const side = document.querySelector('aside.sidebar') || document.body;
  const button = document.createElement('button');
  button.type = 'button';
  button.textContent = 'BeamNG · BetterCAN';
  button.style.cssText = 'margin:6px 10px;padding:7px 10px;align-self:start;border:1px solid #3972ad;background:#162b43;color:#edf6ff;border-radius:5px;font:600 13px system-ui;cursor:pointer';
  if (side === document.body) button.style.cssText += ';position:fixed;bottom:0;right:0;z-index:50';
  const brand = side.querySelector('.brand');
  if (brand) brand.after(button);
  else side.append(button);
  let active = false, busy = false;
  async function update(change = false) {
    if (busy || (!change && document.hidden)) return;
    busy = true;
    try {
      const res = await fetch('/api/bmwemu/game-link', change ? {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({enabled: !active})
      } : {cache: 'no-store'});
      const info = await res.json();
      if (!res.ok) throw new Error(info.error || res.statusText);
      active = info.enabled;
      button.disabled = !info.available && !active;
      button.textContent = !active ? 'BeamNG · BetterCAN' :
        info.sample ? 'BeamNG · ' + info.rate + ' Hz' : 'BeamNG · UDP …';
      button.setAttribute('aria-pressed', String(active));
      button.style.background = active ? '#0665c2' : '#162b43';
      button.style.opacity = button.disabled ? '0.55' : '1';
      button.title = button.disabled ? 'Start a virtual CAN head unit / 请先启动支持虚拟 CAN 的车机' :
        active ? 'Disconnect / 断开' : 'Connect / 连接';
    } catch (e) {
      button.title = e.message;
      button.textContent = 'BeamNG · ' + e.message;
    } finally {
      busy = false;
    }
  }
  button.onclick = () => update(true);
  update();
  setInterval(() => update(), 1200);
})();
