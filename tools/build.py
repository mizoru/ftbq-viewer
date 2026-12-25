"""Build separate texture indexes. No mod code is executed or images redistributed."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote
from collections import defaultdict
import argparse, json, os, re, time

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--cache', type=Path, help='Use previously downloaded tree responses for offline tests')
args = parser.parse_args()
target = root / 'textures'
target.mkdir(exist_ok=True)
mods = json.loads((root / 'mods.json').read_text())
indexes = defaultdict(list)
aliases = {}

def read(url, filename):
    if args.cache:
        return (args.cache / filename).read_bytes()
    headers = {'User-Agent':'quest-graph-texture-index'}
    if url.startswith('https://api.github.com/') and os.getenv('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers=headers), timeout=70) as response:
                return response.read()
        except OSError:
            if attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))

for key, wanted in mods.items():
    repo, ref = key.split('@')
    if not re.fullmatch(r'[\w.-]+/[\w.-]+', repo) or not re.fullmatch(r'[\w./-]+',ref):
        raise ValueError(key)
    url = f'https://api.github.com/repos/{repo}/git/trees/{quote(ref,safe="")}?recursive=1'
    tree = json.loads(read(url, key.replace('/','_')+'.json'))
    if tree.get('truncated'):
        raise ValueError(f'Incomplete tree for {repo}')
    groups = defaultdict(list)
    for entry in tree['tree']:
        path = entry['path']
        match = re.fullmatch(r'((?:[\w./-]+/)?assets/([\w.-]+)/textures/)((?:[\w.-]+/)*)([\w.-]+)\.png',path)
        if not match:
            continue
        base, ns, folder, name = match.groups()
        if ns not in wanted or 'TODO/' in path:
            continue
        if ns != 'extrautils2' and not folder.startswith(('item/','items/','block/','blocks/','fluid/','entity/skull/')):
            continue
        if ns=='tconstruct' and '/tool/' in path and '_tconstruct_' in name and not name.endswith('_tconstruct_wood'):
            continue
        groups[ns,base,folder].append(name)
    for (ns,base,folder), names in groups.items():
        indexes[ns].append([f'{repo}/{ref}/{base}',folder,' '.join(names)])
    if repo in ('GregTechCEu/GregTech','GregTechCE/GregTech'):
        url = f'https://raw.githubusercontent.com/{repo}/{ref}/src/main/java/gregtech/common/items/MetaItem1.java'
        java = read(url,repo.split('/')[0]+'.java').decode()
        offset = 32000 if repo.startswith('GregTechCE/') else 0
        for number, name in re.findall(r'addItem\(\s*(\d+),\s*"([\w.]+)"', java):
            aliases[str(offset+int(number))] = name
    print(repo, sum(map(len,groups.values())))

missing = set(sum(mods.values(),[]))-indexes.keys()
if missing:
    raise ValueError(f'No textures found for {missing}')
for ns, folders in indexes.items():
    data = {'folders':folders}
    if ns=='gregtech':
        data['variants']=aliases
    payload=json.dumps(data,separators=(',',':'))
    (target/(ns+'.json')).write_text(payload, encoding='utf8')
    # file:// cannot fetch adjacent JSON in most browsers. Local copies use the same data as scripts.
    if not os.getenv('GITHUB_ACTIONS'):
        (target/(ns+'.js')).write_text(f'registerTextures({json.dumps(ns)},{payload});',encoding='utf8')
print(len(indexes),'namespaces,',sum(len(row[2].split()) for rows in indexes.values() for row in rows),'textures')
manifest=json.dumps(sorted(indexes))
(target/'manifest.json').write_text(manifest,encoding='utf8')
if not os.getenv('GITHUB_ACTIONS'):
    (target/'manifest.js').write_text(f'registerTextures("manifest",{manifest});',encoding='utf8')
