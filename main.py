import asyncio
import re
import os
from telethon import TelegramClient, events
from playwright.async_api import async_playwright

# --- CONFIGURAÇÕES ---
API_ID = "39934500"
API_HASH = 'a48d272a0ce9a6fa035f42479e24dd56'
GRUPO_WHATSAPP = 'Testes Bot'
CANAIS_FONTE = ['ofertasbenevides', 'jptechofertasgerais', 'cupomonline', 'pechinchou']

# Garante que o Nitro 5 processe apenas uma janela por vez
semaforo = asyncio.Semaphore(1)

def converter_link(texto):
    if "amazon.com.br" in texto:
        texto = re.sub(r'tag=[^&]+', 'tag=sua_tag-20', texto)
        if "tag=" not in texto:
            sep = "&" if "?" in texto else "?"
            texto += f"{sep}tag=sua_tag-20"
    return texto

async def enviar_e_fechar(texto, caminho_imagem=None):
    async with semaforo:
        async with async_playwright() as p:
            # headless=False para você ver o processo e validar os cliques
            browser = await p.chromium.launch_persistent_context('user_data', headless=False, slow_mo=500)
            page = await browser.new_page()
            
            try:
                print("⏳ Iniciando ciclo de envio...")
                await page.goto('https://web.whatsapp.com', wait_until="networkidle")
                
                # 1. Busca o grupo
                search = 'div[contenteditable="true"] >> nth=0'
                await page.wait_for_selector(search, timeout=60000)
                await page.fill(search, GRUPO_WHATSAPP)
                await asyncio.sleep(3)
                await page.click(f'span[title="{GRUPO_WHATSAPP}"]')
                
                if caminho_imagem and os.path.exists(caminho_imagem):
                    # Processo de Imagem
                    await page.click('button[aria-label="Anexar"]')
                    await page.wait_for_selector('[aria-label="Fotos e vídeos"]', timeout=10000)
                    async with page.expect_file_chooser() as fc_info:
                        await page.click('[aria-label="Fotos e vídeos"]')
                    file_chooser = await fc_info.value
                    await file_chooser.set_files(caminho_imagem)

                    # Tenta identificar o campo de legenda
                    legenda_sel = 'div[aria-label="Adicionar legenda"]'
                    try:
                        await page.wait_for_selector(legenda_sel, timeout=5000)
                        await page.focus(legenda_sel)
                        await asyncio.sleep(0.5)
                        await page.fill(legenda_sel, texto)
                        print("Legenda: campo padrão encontrado.")
                    except Exception:
                        # Tenta alternativas se o campo padrão não existir
                        alt_legenda_sel = 'div[contenteditable="true"]'
                        try:
                            await page.wait_for_selector(alt_legenda_sel, timeout=3000)
                            await page.focus(alt_legenda_sel)
                            await asyncio.sleep(0.5)
                            await page.fill(alt_legenda_sel, texto)
                            print("Legenda: campo alternativo usado.")
                        except Exception:
                            print("Legenda: campo não encontrado, enviando sem descrição.")

                    # Botão de enviar: tenta identificar
                    send_btn = 'div[role="button"][aria-label="Enviar"]'
                    try:
                        await page.wait_for_selector(send_btn, timeout=5000)
                        await asyncio.sleep(1)
                        await page.click(send_btn)
                        print("Botão de enviar: div[role='button'][aria-label='Enviar'].")
                    except Exception:
                        # Alternativas: botão verde com ícone de seta
                        alt_send_btns = [
                            'span[data-icon="send-filled"]',
                            'button[aria-label="Enviar"]',
                            'button[class*="send"]',
                            'button[role="button"]:has(svg[data-icon="send"])',
                            'button[title="Enviar"]',
                            'button[type="button"]:visible'
                        ]
                        clicked = False
                        for alt_btn in alt_send_btns:
                            try:
                                await page.wait_for_selector(alt_btn, timeout=2000)
                                await asyncio.sleep(1)
                                await page.click(alt_btn)
                                print(f"Botão de enviar: alternativo ({alt_btn}).")
                                clicked = True
                                break
                            except Exception:
                                continue
                        if not clicked:
                            print("Botão de enviar não encontrado, mensagem não enviada.")
                    except Exception:
                        # Alternativas: botão verde com ícone de seta
                        alt_send_btns = [
                            'button[aria-label="Enviar"]',
                            'button[class*="send"]',
                            'button[role="button"]:has(svg[data-icon="send"])',
                            'button[title="Enviar"]',
                            'button[type="button"]:visible'
                        ]
                        clicked = False
                        for alt_btn in alt_send_btns:
                            try:
                                await page.wait_for_selector(alt_btn, timeout=2000)
                                await asyncio.sleep(1)
                                await page.click(alt_btn)
                                print(f"Botão de enviar: alternativo ({alt_btn}).")
                                clicked = True
                                break
                            except Exception:
                                continue
                        if not clicked:
                            print("Botão de enviar não encontrado, mensagem não enviada.")
                else:
                    # Texto simples
                    input_msg = 'footer div[contenteditable="true"]'
                    try:
                        await page.wait_for_selector(input_msg, timeout=5000)
                        await page.focus(input_msg)
                        await asyncio.sleep(0.5)
                        await page.fill(input_msg, texto)
                        await page.keyboard.press("Enter")
                        print("Input de mensagem: padrão.")
                    except Exception:
                        # Alternativa: input pode ser 'div[contenteditable="true"]' fora do footer
                        alt_input_msg = 'div[contenteditable="true"]'
                        try:
                            await page.wait_for_selector(alt_input_msg, timeout=3000)
                            await page.focus(alt_input_msg)
                            await asyncio.sleep(0.5)
                            await page.fill(alt_input_msg, texto)
                            await page.keyboard.press("Enter")
                            print("Input de mensagem: alternativo.")
                        except Exception:
                            print("Input de mensagem não encontrado, mensagem não enviada.")

                print("✅ Sucesso! Aguardando 10s para fechar...")
                await asyncio.sleep(10)
                
            except Exception as e:
                print(f"❌ Erro: {e}")
            finally:
                await browser.close()
                if caminho_imagem and os.path.exists(caminho_imagem):
                    os.remove(caminho_imagem)

async def main():
    tg_client = TelegramClient('sessao_promo', API_ID, API_HASH)

    @tg_client.on(events.NewMessage(chats=CANAIS_FONTE))
    async def handler(event):
        print(f"📢 Oferta de: {event.chat.title}")
        texto = converter_link(event.raw_text or "")
        media = await event.download_media() if event.photo else None
        await enviar_e_fechar(texto, media)

    await tg_client.start()
    print("🚀 Bot monitorando Telegram no Linux...")
    await tg_client.run_until_disconnected()

if __name__ == "__main__":
    asyncio.run(main())