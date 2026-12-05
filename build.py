#!/usr/bin/env python3
"""
新知 · 别处 单页 —— 构建脚本
把 mechanisms.json 注入 template.html，生成自包含的 index.html（无外部依赖、无图片）。

用法：python3 build.py
补了卡片之后：先跑 check_bridges.py，通过后再跑本脚本。
"""
import base64, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, 'template.html')
DATA = os.path.join(HERE, 'mechanisms.json')
CONF = os.path.join(HERE, 'confusions.json')
OUT = os.path.join(HERE, 'index.html')

def js(obj):
    # 防止 </script> 提前结束脚本块
    return json.dumps(obj, ensure_ascii=False).replace('</', '<\\/')

# 图片缺失时的占位图（版权原因可整体删除 img/，构建仍然可用）
PLACEHOLDER = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 160">'
    '<rect width="120" height="160" fill="#F0ECE3"/>'
    '<text x="60" y="86" text-anchor="middle" font-size="14" fill="#A39C8C">素材未附</text>'
    '</svg>'
)

def main():
    data = json.load(open(DATA, encoding='utf-8'))
    html = open(TPL, encoding='utf-8').read()
    html = html.replace('__DATA__', js(data))
    # 困惑样本：只用于本地相似度匹配
    conf = json.load(open(CONF, encoding='utf-8')) if os.path.exists(CONF) else {'items': []}
    html = html.replace('__CONF__', js(conf))
    # 内嵌看山（wave: 首屏 / idle: 备用），保持单文件可携
    missing = []
    for name in ('wave', 'idle'):
        path = os.path.join(HERE, 'img', f'{name}.webp')
        if os.path.exists(path):
            uri = 'data:image/webp;base64,' + base64.b64encode(open(path, 'rb').read()).decode('ascii')
        else:
            missing.append(name)
            uri = 'data:image/svg+xml;base64,' + base64.b64encode(PLACEHOLDER.encode('utf-8')).decode('ascii')
        html = html.replace(f'__KS_{name.upper()}__', uri)
    open(OUT, 'w', encoding='utf-8').write(html)
    cards = sum(len(m['cards']) for m in data['mechanisms'])
    print(f'生成 {OUT}')
    print(f'  机制 {len(data["mechanisms"])} 个，卡片 {cards} 张，体积 {os.path.getsize(OUT)/1024:.1f} KB')
    if missing:
        print(f'  提示：img/{", img/".join(n + ".webp" for n in missing)} 不存在，已用占位图（不影响构建与功能）')

if __name__ == '__main__':
    main()
