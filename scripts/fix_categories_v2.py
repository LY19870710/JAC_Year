# -*- coding: utf-8 -*-
"""
fix_categories_v2.py - For each category on th-jac.com, fetch all papers
and update their local classification. This ensures all papers in a category
are correctly classified, even if they also appear in other categories.
"""
import urllib.request
import json
import re
import sqlite3
import html

CATEGORIES = {
    "3i549s3ou4qr1l2": "高熵陶瓷的制备及工艺技术",
    "i8wlrq61x9c57de": "室温、高温及超高温结构陶瓷",
    "54233nsuqbw771m": "热障涂层、环境障涂层及其他保护性涂层",
    "v4l62c0n9sbl754": "MAX相、MAB相及其二维衍生物",
    "h65t401i76z1obd": "吸波陶瓷与透波陶瓷",
    "i8j6q42e3wa6z60": "透明陶瓷与发光陶瓷",
    "0109q82g6219j6z": "多孔陶瓷与多孔无机膜",
    "rohv3wqt9t02np8": "介电、压电、铁电及功能化耦合材料",
    "gwp99j7bzh76bdq": "无机纳米功能材料",
    "pj185071b17sm6p": "能源转换与能源存储材料",
    "pzy26s8p4s7kk9g": "多铁材料、磁性材料及超导材料",
    "v7kauxttuu933qg": "敏感材料及其应用",
    "r562d6m8d977l01": "环境净化与环境修复材料",
    "ws3ul5ml271j6sm": "玻璃、玻璃陶瓷及地质聚合物陶瓷",
    "4w880n4430j79p5": "生物陶瓷",
    "452ssk21sv001ry": "增材制造及3D/4D打印技术",
    "51m6f7o242j12d9": "工艺技术 (粉体、成型、烧结、连接等)",
    "01dg95gy3ju4zjx": "性能测试与评价技术",
    "18t9050waob1ep1": "材料计算与模拟",
}

BASE = "https://www.th-jac.com/hbr/paperlist/__data.json"
DB_PATH = r"D:\Claw\JAC_Year\jac_articles.db"

# Step 1: For each category, fetch all papers and update their classification
conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

for tagid, cat_name in CATEGORIES.items():
    url = f"{BASE}?tagid={tagid}&x-sveltekit-invalidated=00001"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode())
    
    nodes = data.get('nodes', [])
    if len(nodes) < 5:
        continue
    inner = nodes[4].get('data', [])
    ref_map = inner[0]
    papers = inner[1] if ref_map.get('papers') == 1 else inner[ref_map['papers']]
    
    updated = 0
    for idx in papers:
        paper = inner[idx]
        link = paper.get('link', '')
        if isinstance(link, int) and link < len(inner):
            link = inner[link]
        doi_match = re.search(r'(\d+\.\d+/JAC\.\d+\.\d+)', link)
        if doi_match:
            doi = doi_match.group(1)
            c.execute("UPDATE articles SET research_area_zh = ? WHERE doi = ?", (cat_name, doi))
            if c.rowcount > 0:
                updated += 1
    
    print(f"{cat_name}: {len(papers)} papers, {updated} updated")

conn.commit()

# Step 2: Show final comparison
c.execute("SELECT research_area_zh, COUNT(*) FROM articles GROUP BY research_area_zh ORDER BY COUNT(*) DESC")
local_dist = {row[0]: row[1] for row in c.fetchall()}

thjac_dist = {}
for tagid, cat_name in CATEGORIES.items():
    url = f"{BASE}?tagid={tagid}&x-sveltekit-invalidated=00001"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode())
    nodes = data.get('nodes', [])
    if len(nodes) > 4:
        inner = nodes[4].get('data', [])
        ref_map = inner[0]
        papers = inner[1] if ref_map.get('papers') == 1 else inner[ref_map['papers']]
        thjac_dist[cat_name] = len(papers)

print(f"\n{'Category':<30} {'Local':<8} {'th-jac':<8} {'Diff':<8}")
print("-" * 60)
all_cats = set(list(local_dist.keys()) + list(thjac_dist.keys()))
for cat in sorted(all_cats):
    local = local_dist.get(cat, 0)
    thjac = thjac_dist.get(cat, 0)
    diff = local - thjac
    diff_str = f" ({diff:+d})" if diff != 0 else ""
    print(f"{cat:<30} {local:<8} {thjac:<8}{diff_str}")

conn.close()
print("\nDone!")
