"""Compose the same unbranded cockpit for the private runner and the candidate."""
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parent
HEADER="""<header class="pair-header">
  <nav id="nav" aria-label="切换页面">
    <a href="#/ambientes" data-route="ambientes" class="pair-home">
      <svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">
       <path d="M2 15a8.35 8.35 0 1 1 16 0M10 12l4-5" stroke-linecap="round"/><circle cx="10" cy="12" r="1.4"/>
      </svg>启动页</a>
    <a href="#/execucao" data-route="execucao" id="nav-run" hidden>运行画面<span id="nav-run-name" hidden></span></a>
    <details class="pair-more" id="launch-more">
      <summary>更多</summary>
      <div class="pair-links">
        <a href="#/catalog" data-route="catalog">全部环境</a>
        <a href="#/entryevo" data-route="entryevo">EntryNav2 固件</a>
        <a href="#/coding" id="nav-coding" data-route="coding">编码</a>
        <a href="#/estatisticas" data-route="estatisticas">高级统计</a>
        <button type="button" id="files-folder">文件目录</button>
      </div>
    </details>
  </nav>
  <div class="pair-head-end">
    <span id="conn" role="status"><span class="pair-led"></span><span id="conn-text">已连接</span></span>
    <select id="ui-lang" aria-label="界面语言"></select>
  </div>
</header>"""
ICON="""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">
<rect width="32" height="32" rx="7" fill="#121922"/>
<path d="M5 23a12 12 0 1 1 22 0" fill="none" stroke="#91d3ff" stroke-width="2.5" stroke-linecap="round"/>
<path d="M16 19l7-9" stroke="#edf6ff" stroke-width="2" stroke-linecap="round"/>
<circle cx="16" cy="19" r="2.6" fill="#edf6ff"/></svg>"""


def once(text,a,b):
    if text.count(a)!=1:raise ValueError('页面模板已变化 '+repr(a[:60]))
    return text.replace(a,b,1)


def between(text,start,end,replacement):
    a=text.index(start)
    b=text.index(end,a+1)
    return text[:a]+replacement+text[b:]


def page(html,ident):
    html=once(html,'<script>if(window.idemuNative)document.documentElement.classList.add("desktop");</script>','')
    html=between(html,'<title>','</title>','<title>BMWEmu · 车机与仪表')
    html=between(html,'<div class="app">','<main id="view"', '<div class="pair-app">\n'+HEADER+'\n')
    html=between(html,'<noscript>','</noscript>','<noscript><p>请启用 JavaScript 以操作车机和仪表。</p>')
    html=once(html,'</head>','<link rel="stylesheet" href="garage.css?v='+ident+'">\n</head>')
    html=once(html,'href="favicon.svg"','href="favicon.svg?v='+ident+'"')
    html=once(html,'<html lang="en">','<html lang="zh-CN">')
    for name in ('app.js','run.js','util.js','coding.js'):
        html,n=re.subn('src="'+re.escape(name)+r'(?:\?[^"]+)?"','src="'+name+'?v='+ident+'"',html)
        if n!=1:raise ValueError(name)
    if re.search('idemu',html,re.I):
        raise ValueError('启动页存在旧名称')
    return html


def application(js):
    js=between(js,'  const ROUTES =','  let current =',"""  const ROUTES = {ambientes:'envs',catalog:'catalog',execucao:'run',instrument:'instrument',estatisticas:'stats',entryevo:'entryevo',coding:'coding',novo:'wizard'};
""")
    js=once(js,'return ROUTES[n] ? n : null;', "return Object.prototype.hasOwnProperty.call(ROUTES,n) ? n : null;")
    js=once(js,"if (!n) n = IDE.state.running ? 'execucao' : 'ambientes';","""if (!n) n = 'ambientes';
    if (n==='instrument' && IDE.state.pair?.mode!=='cluster') n='ambientes';
    if (n==='execucao' && !IDE.state.running) n=IDE.state.pair?.mode==='cluster'?'instrument':'ambientes';""")
    js=once(js,"nr.hidden = !(IDE.state.running || currentName === 'execucao');","""const solo=IDE.state.pair?.mode==='cluster';
    nr.hidden=!(IDE.state.running || solo);
    nr.href=solo?'#/instrument':'#/execucao';
    nr.dataset.route=solo?'instrument':'execucao';
    nr.classList.toggle('active',currentName===nr.dataset.route);""")
    js=once(js,'    const view = ROUTES[n];',"    document.getElementById('launch-more').open=false;\n    const view = ROUTES[n];")
    js=once(js,"'Conectado ao servidor do IDEMu Better'","'Conectado'")
    # Retain the original catalog, its operations, IDE.brandName and tools.
    js=once(js,"  IDE.views.envs = { mount: envsMount };",
            "  IDE.views.catalog = { mount: envsMount };\n"+(ROOT/'garage.js').read_text('utf8'))
    js=once(js,"    document.getElementById('files-folder').addEventListener", """    const menu=document.getElementById('launch-more');
    document.addEventListener('click',e=>{if(menu.open&&!menu.contains(e.target))menu.open=false});
    document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.open){menu.open=false;menu.querySelector('summary').focus()}});
    document.getElementById('files-folder').addEventListener('click',()=>{menu.open=false});
    document.getElementById('files-folder').addEventListener""")
    js=once(js,"  const { h, ic, api, post, toast, toastErr } = IDE;",
            "  if(window.idemuNative)document.documentElement.classList.add('desktop');\n  const { h, ic, api, post, toast, toastErr } = IDE;")
    return js


def resources(ui,ident):
    ui=Path(ui)
    util=(ui/'util.js').read_text('utf8').replace('Sem conexão com o servidor do IDEMu Better.','服务器连接中断。')
    return {'util.js':(util.encode(),'application/javascript'),
            'index.html':(page((ui/'index.html').read_text('utf8'),ident).encode(),'text/html'),
            'favicon.svg':(ICON.encode(),'image/svg+xml'),
            'garage.css':((ROOT/'garage.css').read_bytes(),'text/css'),
            'app.js':(application((ui/'app.js').read_text('utf8')).encode(),'application/javascript')}


def private_handler(handler,ui,ident):
    stock=resources(ui,ident)
    class LocalPage(handler):
        def static(self,path):
            name=path.removeprefix('/one-ui/').removeprefix('/') or 'index.html'
            if name in stock:
                data,mime=stock[name]
                return self._send(200,data,mime+'; charset=utf-8')
            return super().static(path)
    return LocalPage
