import asyncio
from playwright.async_api import async_playwright
from datetime import datetime

URL = "https://nikasoft.ru/11008053"
CLASS_NAME = "7А"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1280, "height": 900})
        await page.goto(URL, wait_until="networkidle")
        await page.wait_for_timeout(3000)

        # Пытаемся найти и нажать на 7А (учитывая русскую или английскую букву А)
        clicked = False
        for variant in ["7А", "7а", "7A", "7a", "7 «А»"]:
            el = page.locator(f"text='{variant}'").first
            if await el.count() > 0:
                await el.click()
                clicked = True
                break
        
        if not clicked:
            # Если точного совпадения нет, ищем частичное
            el = page.locator("text=/7\\s*[АаAa]/").first
            if await el.count() > 0:
                await el.click()

        await page.wait_for_timeout(2000)

        # Извлекаем текст всех ячеек расписания со страницы
        schedule_data = await page.evaluate("""() => {
            const tables = Array.from(document.querySelectorAll('table'));
            if (!tables.length) return document.body.innerText;
            return tables.map(t => Array.from(t.rows).map(r => 
                Array.from(r.cells).map(c => c.innerText.trim().replace(/\\n+/g, ' '))
            ));
        }""")
        await browser.close()

    # Формируем красивый HTML в стиле Google Pixel (Material You Green)
    now_str = datetime.now().strftime("%d.%m %H:%M")
    
    # Превращаем сырые строки таблицы в аккуратные карточки
    cards_html = ""
    if isinstance(schedule_data, list):
        for table in schedule_data:
            for row in table:
                clean_row = [cell for cell in row if cell]
                if len(clean_row) >= 2:
                    num = clean_row[0]
                    info = " • ".join(clean_row[1:])
                    cards_html += f"""
                    <div class="lesson">
                        <div class="num">{num[:4]}</div>
                        <div class="subj">{info}</div>
                    </div>"""
    
    if not cards_html:
        cards_html = f'<div class="lesson"><div class="subj" style="white-space:pre-wrap;font-size:12px;">{schedule_data}</div></div>'

    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>7А • Лицей №3</title>
<style>
  :root {{
    --bg: #111411; --surface: #1b201b; --high: #242b24;
    --primary: #9cd67e; --on-primary: #103800; --text: #e1e4de; --muted: #a1aba0;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Roboto', sans-serif; }}
  body {{ background: var(--bg); color: var(--text); padding: 10px; }}
  .shell {{ background: var(--surface); border-radius: 28px; padding: 14px; border: 1px solid #3c473b; }}
  .hdr {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }}
  .badge {{ font-size: 11px; font-weight: 700; color: var(--primary); text-transform: uppercase; }}
  .title {{ font-size: 18px; font-weight: 700; }}
  .upd {{ background: var(--high); color: var(--primary); padding: 4px 10px; border-radius: 100px; font-size: 11px; }}
  .list {{ display: flex; flex-direction: column; gap: 6px; }}
  .lesson {{ background: var(--high); border-radius: 18px; padding: 10px 12px; display: flex; align-items: center; gap: 10px; }}
  .num {{ background: var(--primary); color: var(--on-primary); font-weight: 700; padding: 4px 8px; border-radius: 100px; font-size: 11px; white-space: nowrap; }}
  .subj {{ font-size: 13px; font-weight: 500; line-height: 1.35; }}
</style>
</head>
<body>
<div class="shell">
  <div class="hdr">
    <div>
      <div class="badge">Лицей №3 • 7 «А»</div>
      <div class="title">Расписание на неделю</div>
    </div>
    <div class="upd">↻ {now_str}</div>
  </div>
  <div class="list">{cards_html}</div>
</div>
</body>
</html>"""

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)

asyncio.run(main())
