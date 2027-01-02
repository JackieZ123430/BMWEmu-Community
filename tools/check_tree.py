"""Audit tracked release files, local links and Python syntax, including in a ZIP export."""
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parents[1]
names = (subprocess.check_output(['git', 'ls-files', '-z'], cwd=root).decode().split('\0')[:-1]
         if (root / '.git').exists() else [f.relative_to(root).as_posix() for f in root.rglob('*')
                                            if f.is_file() and '__pycache__' not in f.parts])
allowed = {'.py', '.cpp', '.css', '.js', '.md', '.yml'}
files = set(names)
errors = []
media = set()
video_url = 'https://github.com/JackieZ123430/BMWEmu-Community/raw/refs/heads/main/docs/video/'
for name in names:
    path = root / name
    if not path.is_file() or path.is_symlink():
        errors.append(name)
        continue
    if name.startswith('docs/images/') and path.suffix == '.png':
        if not path.read_bytes().startswith(b'\x89PNG\r\n\x1a\n'):
            errors.append(name)
        continue
    if re.fullmatch(r'docs/(motion/[a-z0-9-]+\.gif|video/[a-z0-9-]+\.mp4)', name):
        media.add(name)
        with path.open('rb') as stream:
            header = stream.read(16)
        if path.suffix == '.gif':
            valid = header.startswith(b'GIF89a')
        else:
            valid = header[4:8] == b'ftyp'
        if not valid:
            errors.append('Invalid recording format: ' + name)
        continue
    if path.suffix not in allowed and name not in {'.gitignore', '.gitattributes', 'LICENSE', 'NOTICE', 'CITATION.cff',
            'docs/index.html', 'docs/.nojekyll',
            'licenses/IDEmu-NOTICE', 'licenses/IDEmu-LICENSE', 'licenses/HMIEmu-NOTICE', 'licenses/HMIEmu-LICENSE'}:
        errors.append(name)
        continue
    text = path.read_text(encoding='utf-8-sig')
    if path.suffix == '.py':
        compile(text, name, 'exec')
    if re.search(r'(?i)\b[A-Z]:[\\/]Users[\\/]|-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}',text):
        errors.append('Private data in ' + name)
    if path.suffix in {'.md', '.html'}:
        for url in re.findall(r'(?:\]\(|src="|href=")([^")\s]+)', text):
            if url.startswith(video_url):
                if 'docs/video/' + url[len(video_url):] not in files:
                    errors.append(f'{name} -> {url}')
                continue
            if path.suffix == '.html' and (url in ('?lang=zh', '?lang=en') or url.startswith('data:image/svg+xml,')):
                continue
            if url.startswith(('http://', 'https://', '#')):
                continue
            dest = (path.parent / url.split('#')[0]).resolve().relative_to(root).as_posix()
            if dest not in files and not any(f.startswith(dest + '/') for f in files):
                errors.append(f'{name} -> {url}')
for name in ('LICENSE', 'NOTICE', 'CITATION.cff', 'README.md', 'BMWEmu.py', 'src/idrive_link/game_targets.py'):
    if name not in files:
        errors.append('Missing ' + name)


def readme_signature(filename):
    """Check shared examples and figures while allowing localized text and heading IDs."""
    doc = (root / filename).read_text(encoding='utf-8')
    links = re.findall(r'(?:\]\(|href="|src=")([^")\s]+)', doc)
    headings = re.findall(r'^(#{2,}) (.+)$', doc, re.M)
    site = 'https://jackiez123430.github.io/BMWEmu-Community/'
    anchors = {'#bmwemu': 'top', site + '?lang=zh': site}
    for index, (_, label) in enumerate(headings):
        slug = re.sub(r'[^\w -]', '', label.lower()).replace(' ', '-')
        anchors['#' + slug] = str(index)
    return {
        'heading levels': [level for level, _ in headings],
        'links and images': [anchors.get(url, url) for url in links
                             if url not in ('README.md', 'README.zh-CN.md')],
        'commands and parameters': re.findall(r'```.*?```|`[^`\n]+`', doc, re.S),
        'tables': [(row.count('|'), re.findall(r'\d+(?:[.,]\d+)*', row))
                   for row in doc.splitlines() if row.startswith('|')],
        'notices': re.findall(r'^- Required Notice:.*$', doc, re.M),
    }


default_readme = readme_signature('README.md')
translated_readme = readme_signature('README.zh-CN.md')
notice_lines = re.findall(r'^Required Notice:.*$', (root / 'NOTICE').read_text(encoding='utf8'), re.M)
expected = ['Required Notice: Copyright 2027 JackieZ123430']
for upstream in ('IDEmu', 'HMIEmu'):
    original = (root / 'licenses' / (upstream + '-NOTICE')).read_text(encoding='utf8')
    expected.extend(re.findall(r'^Required Notice:.*$', original, re.M))
for line in expected:
    if line not in notice_lines:
        errors.append('Missing from NOTICE: ' + line)
for name in ('README.md', 'README.zh-CN.md', 'docs/RIGHTS.md', 'docs/index.html',
             'src/idrive_link/garage.js'):
    text = (root / name).read_text(encoding='utf8')
    for line in notice_lines:
        if line not in text:
            errors.append(f'{name} missing {line}')

readme_media = {u.replace(video_url, 'docs/video/') for u in default_readme['links and images']
                if u.startswith(('docs/motion/', video_url))}
for unused in sorted(media - readme_media):
    errors.append('Recording missing from the README: ' + unused)
for field, expected in default_readme.items():
    if translated_readme[field] != expected:
        errors.append('English and Chinese READMEs differ in ' + field)

if errors:
    raise SystemExit('\n'.join(errors))
print(len(files), 'files checked. Allowed types, syntax, local links and basic private-data checks passed.')
