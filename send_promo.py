import asyncio
from playwright.async_api import async_playwright

async def enviar_promocao(grupo_nome, texto_promo):
    async with async_playwright() as p:
        browser = await p.chromium.launch_persistent_context(
            'user_data', 
            headless=False, 
            slow_mo=500   
        )
        page = await browser.new_page()
        
        print(f"⏳ Carregando o WhatsApp Web...")
        await page.goto('https://web.whatsapp.com')

        try:

            print(f"🔍 Procurando o grupo: {grupo_nome}")
            search_selector = 'div[contenteditable="true"]'
            await page.wait_for_selector(search_selector, timeout=60000)
            

            await page.fill(search_selector, grupo_nome)
            await asyncio.sleep(3) 
            

            await page.click(f'span[title="{grupo_nome}"]')
            await asyncio.sleep(2)

  
            print(f"✍️ Escrevendo mensagem...")
    
            await page.keyboard.type(texto_promo)
            await page.keyboard.press("Enter")
            
            print(f"✅ Sucesso! Mensagem enviada para {grupo_nome}")
            await asyncio.sleep(5) 
            
        except Exception as e:
            print(f"❌ Erro detalhado: {e}")
        
        await browser.close()

if __name__ == "__main__":

    nome_do_grupo = "Testes Bot" 
    mensagem = "🔥 Teste de automação no Linux!\n\nLink: https://amazon.com.br/teste"
    
    asyncio.run(enviar_promocao(nome_do_grupo, mensagem))