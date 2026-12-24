"""Download pinned official GGUF weights used in the experiment."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
MODELS = [
    ('Qwen/Qwen2.5-0.5B-Instruct-GGUF', '9217f5db79a29953eb74d5343926648285ec7e67', 'qwen2.5-0.5b-instruct-q4_k_m.gguf'),
    ('Qwen/Qwen2.5-1.5B-Instruct-GGUF', '91cad51170dc346986eccefdc2dd33a9da36ead9', 'qwen2.5-1.5b-instruct-q4_k_m.gguf'),
]

def acquire(item):
    repo, commit, name = item
    url = f'https://huggingface.co/{repo}/resolve/{commit}/{name}'
    path = ROOT / 'models' / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        temporary = path.with_suffix('.partial')
        req = urllib.request.Request(url, headers={'User-Agent':'HCLM-financial-QA-research/1.0'})
        print(f'Downloading {name}', flush=True)
        with urllib.request.urlopen(req, timeout=60) as response, temporary.open('wb') as out:
            while chunk := response.read(8 * 1024 * 1024):
                out.write(chunk)
        temporary.replace(path)
    h = hashlib.sha256()
    with path.open('rb') as f:
        while chunk := f.read(8 * 1024 * 1024): h.update(chunk)
    result = {'repository':repo, 'revision':commit, 'filename':name, 'url':url,
              'size_bytes':path.stat().st_size, 'sha256':h.hexdigest(), 'quantization':'Q4_K_M',
              'license':'Apache-2.0', 'downloaded_utc':datetime.now(timezone.utc).isoformat()}
    print(json.dumps(result), flush=True)
    return result

if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=2) as pool:
        records = list(pool.map(acquire, MODELS))
    (ROOT / 'models' / 'manifest.json').write_text(json.dumps(records,indent=2))
