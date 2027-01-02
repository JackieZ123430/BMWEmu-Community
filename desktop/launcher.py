"""Local desktop launcher. No open web listener until the selected runtime starts."""
import locale
import os
from pathlib import Path
import subprocess
import sys
import threading
import queue
from . import COPYRIGHT, LICENSE_NAME, VERSION, license_text


def open_window(root):
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    from tkinter.scrolledtext import ScrolledText

    ui = tk.Tk()
    ui.title('BMWEmu')
    ui.minsize(610, 375)
    zh = (locale.getlocale()[0] or os.environ.get('LANG', '')).lower().startswith(('zh', 'chinese'))
    def t(en, cn):
        return cn if zh else en

    box = ttk.Frame(ui, padding=18)
    box.pack(fill='both', expand=True)
    box.columnconfigure(0, weight=1)
    box.rowconfigure(6, weight=1)
    ttk.Label(box, text='BMWEmu', font=('Helvetica', 24, 'bold')).grid(row=0, column=0, sticky='w')
    ttk.Label(box, text=VERSION + '   /   ' + sys.platform).grid(row=0, column=1, sticky='e')
    ttk.Label(box, text=t('Local runtime folder', '本机运行环境目录')).grid(row=1, column=0, sticky='w', pady=(16,4))
    folder = tk.StringVar(value=os.environ.get('BMWEMU_RUNTIME', ''))
    path = ttk.Entry(box, textvariable=folder, width=52)
    path.grid(row=2, column=0, sticky='ew', padx=(0,8))
    def choose():
        result = filedialog.askdirectory(parent=ui, mustexist=True)
        if result:
            folder.set(result)
    ttk.Button(box, text=t('Browse…','浏览…'), command=choose).grid(row=2, column=1, sticky='e')
    hint = t('Select the folder containing idemu/server.py or the Windows cockpit one.py.',
             '选择包含 idemu/server.py 的原生引擎目录，或包含 one.py 的 Windows 驾驶舱目录。')
    ttk.Label(box, text=hint, wraplength=580).grid(row=3, column=0, columnspan=2, sticky='w', pady=(6,12))
    bar = ttk.Frame(box)
    bar.grid(row=4, column=0, columnspan=2, sticky='w')
    log = ScrolledText(box, height=10, width=66, wrap='word', background='#0a1523',
                       foreground='#d9eeff', padx=10, pady=8, borderwidth=0)
    log.grid(row=6, column=0, columnspan=2, sticky='nsew', pady=(14,0))
    log.configure(state='disabled')
    legal = ttk.Frame(box)
    legal.grid(row=7, column=0, columnspan=2, sticky='ew', pady=(10,0))
    legal.columnconfigure(0, weight=1)
    owner = t('Original BMWEmu contributions', 'BMWEmu 原创部分')
    ttk.Label(legal, text=f'{owner} {COPYRIGHT}').grid(row=0, column=0, sticky='w')

    def show_terms():
        try:
            text = license_text(root)
        except OSError as exc:
            messagebox.showerror(LICENSE_NAME, str(exc), parent=ui)
            return
        win = tk.Toplevel(ui)
        win.title(t('Copyright and license', '版权与许可') + ' · BMWEmu')
        win.transient(ui)
        viewer = ScrolledText(win, width=82, height=23, wrap='word', padx=12, pady=12)
        viewer.pack(fill='both', expand=True)
        viewer.insert('1.0', text)
        viewer.configure(state='disabled')
        ttk.Button(win, text=t('Close', '关闭'), command=win.destroy).pack(pady=8)
        win.bind('<Escape>', lambda _: win.destroy())
        viewer.focus_set()

    ttk.Button(legal, text=LICENSE_NAME, command=show_terms).grid(row=0, column=1, sticky='e')

    def write(msg):
        log.configure(state='normal')
        log.insert('end', msg.rstrip() + '\n')
        log.see('end')
        log.configure(state='disabled')
    write(t('Self-test and live BetterCAN monitoring work without firmware.',
            '自检和 BetterCAN 监听可以单独使用，无需固件。'))
    events = queue.Queue()
    children = {}
    python = Path(sys.executable)
    if python.name.lower() == 'pythonw.exe':
        python = python.with_name('python.exe')
    def run(mode):
        args = [str(python), '-E', '-B', '-s', '-X', 'utf8', '-u', str(root / 'BMWEmu.py'), '--' + mode]
        if mode in children:
            if mode == 'listen':
                children[mode].terminate()
            return
        if mode in ('start','install','check'):
            if not folder.get().strip():
                choose()
            if not folder.get().strip():
                return
            target = Path(folder.get()).expanduser().resolve()
            if mode == 'install':
                if 'start' in children or 'check' in children:
                    write(t('Finish the current operation before installing.', '请先结束当前操作。'))
                    return
                if not messagebox.askokcancel('BMWEmu', t('Back up and update the stopped Windows cockpit in ',
                                                          '备份并更新已停止的 Windows 驾驶舱目录 ') + str(target) + '?'):
                    return
            if mode == 'start' and ('install' in children or 'listen' in children):
                write(t('Finish installation or stop the monitor first.', '请先完成安装或停止监听。'))
                return
            args.extend(['--runtime', str(target)])
        if mode == 'listen' and 'start' in children:
            write(t('Use BeamNG in the cockpit while the engine is running.', '运行车机时请使用驾驶舱内的 BeamNG。'))
            return
        write('BMWEmu  /  ' + mode)
        options = {'creationflags': subprocess.CREATE_NO_WINDOW} if os.name == 'nt' else {}
        try:
            child = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     encoding='utf-8', errors='replace', **options)
        except OSError as e:
            write(str(e))
            return
        children[mode] = child
        if mode == 'listen':
            monitor.configure(text=t('Stop UDP','停止监听'))
        def collect():
            import time
            last = 0
            with child.stdout:
                for line in child.stdout:
                    if mode == 'listen' and time.monotonic()-last < .12 and 'km/h' in line:
                        continue
                    events.put((mode, line))
                    last = time.monotonic()
            events.put((mode, child.wait()))
        threading.Thread(target=collect, daemon=True).start()

    def add(mode, en, cn):
        btn = ttk.Button(bar, text=t(en,cn), command=lambda:run(mode))
        btn.pack(side='left', padx=(0,6))
        return btn
    add('start','Start','启动')
    add('check','Check','检查')
    if os.name == 'nt':
        add('install','Install','安装')
    add('self-test','Self-test','自检')
    monitor = add('listen','BetterCAN','BetterCAN')
    def poll():
        for _ in range(60):
            try:
                mode, msg = events.get_nowait()
            except queue.Empty:
                break
            if isinstance(msg, int):
                children.pop(mode, None)
                if mode == 'listen':
                    monitor.configure(text='BetterCAN')
                else:
                    write(mode + ' · ' + str(msg))
            else:
                write(msg)
            if int(log.index('end-1c').split('.')[0]) > 550:
                log.configure(state='normal')
                log.delete('1.0', '151.0')
                log.configure(state='disabled')
        ui.after(80, poll)
    def close():
        if 'install' in children:
            return
        if 'start' in children:
            if not messagebox.askokcancel('BMWEmu', t('Stop the head unit in the browser first. Close the local server?',
                                                    '请先在浏览器停止车机。关闭本地服务？')):
                return
        for child in children.values():
            if child.poll() is None:
                child.terminate()
        ui.destroy()
    ui.protocol('WM_DELETE_WINDOW', close)
    poll()
    ui.mainloop()
    return 0
