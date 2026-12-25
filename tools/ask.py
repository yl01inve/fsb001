#!/usr/bin/env python3
"""Ask a model on the local llama21000 OpenAI-compatible endpoint.

usage: ask.py <model> <prompt-file> <out-file> [--img img1.png img2.png ...] [maxtok]
"""
import sys, json, base64, urllib.request, pathlib

API = 'http://127.0.0.1:21000/v1/chat/completions'

def img_part(p):
    b = pathlib.Path(p).read_bytes()
    mt = 'image/png'
    if p.lower().endswith(('.jpg', '.jpeg')): mt = 'image/jpeg'
    if p.lower().endswith('.gif'): mt = 'image/gif'
    if p.lower().endswith('.webp'): mt = 'image/webp'
    return {"type": "image_url", "image_url": {"url": f"data:{mt};base64,{base64.b64encode(b).decode()}"}}

def main():
    args = sys.argv[1:]
    model = args[0]; pf = args[1]; of = args[2]
    rest = args[3:]
    imgs = []
    maxtok = 2048
    i = 0
    while i < len(rest):
        if rest[i] == '--img':
            i += 1
            while i < len(rest) and not rest[i].isdigit() and rest[i] != '--img':
                imgs.append(rest[i]); i += 1
        else:
            maxtok = int(rest[i]); i += 1
    text = pathlib.Path(pf).read_text()
    content = [{"type": "text", "text": text}] + [img_part(p) for p in imgs]
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": content}],
                       "max_tokens": maxtok}).encode()
    req = urllib.request.Request(API, data=body, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=1200) as r:
        d = json.load(r)
    msg = d['choices'][0]['message']
    out = msg.get('content') or ''
    pathlib.Path(of).write_text(out)
    print(f'[{model}] {len(out)} chars -> {of}')
    print(out[:600])

if __name__ == '__main__':
    main()
