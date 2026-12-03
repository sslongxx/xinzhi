#!/usr/bin/env python3
"""承接句质检：禁用词 / 复用原文词 / 锚词必须在引文里。加卡片后必跑。"""
import json, os, sys
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mechanisms.json')
d = json.load(open(p, encoding='utf-8'))
BANNED = ['应该','就像','好比','说明','意味着','因为','所以','建议','不妨','试试','需要','你要','你可以']
bad = 0
for m in d['mechanisms']:
    doms = [c['domain'] for c in m['cards']]
    dup = len(doms) - len(set(doms))
    print(f"[{m['status']}] {m['id']}  领域={doms}" + (f"  ⚠ 领域重复{dup}" if dup else ""))
    for c in m['cards']:
        b = c['bridge']
        hits = [w for w in BANNED if w in b]
        used = [a for a in c['anchors'] if a in b]
        inq = [a for a in c['anchors'] if a not in c['quote']]
        if hits or not used or inq:
            bad += 1
            print(f"   ⚠ {c['domain']}: 画线词={hits} 未复用原文词={not used} 锚词不在引文={inq}")
print(f"\n问题数: {bad}" + ("  ✓ 全部通过" if bad == 0 else ""))
sys.exit(1 if bad else 0)
