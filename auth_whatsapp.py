import asyncio
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch_persistent_context(
            'user_data', 
            headless=False 
        )
        page = await browser.new_page()
        await page.goto('https://web.whatsapp.com')
        
        print("💡 Escaneie o QR Code e aguarde o carregamento total das mensagens.")

        await asyncio.sleep(60) 
        
        await browser.close()
        print("✅ Sessão salva com sucesso na pasta 'user_data'!")

asyncio.run(run())