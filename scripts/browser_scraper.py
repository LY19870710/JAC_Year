# -*- coding: utf-8 -*-
"""
browser_scraper.py - Use Playwright to navigate to each category page on th-jac.com
and extract article titles from the DOM.
"""
import asyncio
from playwright.async_api import async_playwright
import json
import re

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

BASE_URL = "https://www.th-jac.com/hbr/paperlist?tagid="

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        result = {}
        
        for tagid, cat_name in CATEGORIES.items():
            url = f"{BASE_URL}{tagid}"
            print(f"\nProcessing: {cat_name}")
            
            await page.goto(url)
            await page.wait_for_load_state('networkidle')
            await page.wait_for_timeout(3000)
            
            # Extract article titles from innerText
            articles = await page.evaluate('''
                () => {
                    let body = document.body.innerText;
                    let lines = body.split('\\n');
                    let articles = [];
                    for (let line of lines) {
                        if (line.includes("Journal of Advanced Ceramics") && line.length > 30) {
                            articles.push(line.trim());
                        }
                    }
                    return articles;
                }
            ''')
            
            result[cat_name] = articles
            print(f"  Found {len(articles)} articles")
        
        await browser.close()
        
        return result

if __name__ == '__main__':
    result = asyncio.run(main())
    
    with open('D:/Claw/JAC_Year/thjac_browser_articles.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print("\nDone!")
