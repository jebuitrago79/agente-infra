"""Bot de Telegram con long polling.

Long polling: el bot le pregunta a Telegram cada pocos segundos si hay mensajes
nuevos. No necesita dominio, IP pública, certificado ni puertos de entrada
abiertos en el VPS (solo tráfico de salida HTTPS).

Uso:  python -m app.bot
"""
import asyncio
import logging

from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from app import config
from app.agent.agente import responder

logging.basicConfig(format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)  # evita que el token salga en los logs
log = logging.getLogger("infrabot")

LIMITE_TELEGRAM = 4096
BIENVENIDA = ("Hola, soy InfraBot, el asistente de Infraestructura de TI.\n"
              "• Pregúntame conceptos de la materia: respondo con el documento y la página de la fuente.\n"
              "• Pídeme cálculos: caída permitida por un SLA, SLA compuesto o subredes IPv4.\n"
              # <code>: Telegram convierte "10.0.0.0/22" en un enlace web si va como texto normal
              "Ejemplo: <code>¿Qué es la elasticidad?</code>  ·  <code>Analiza 10.0.0.0/22</code>")


async def mantener_escribiendo(chat, parar: asyncio.Event):
    """Telegram borra la acción 'escribiendo…' a los 5 s; se renueva cada 4 s."""
    while not parar.is_set():
        await chat.send_action(ChatAction.TYPING)
        try:
            await asyncio.wait_for(parar.wait(), timeout=4)
        except asyncio.TimeoutError:
            pass


async def inicio(update: Update, _: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(BIENVENIDA, parse_mode="HTML")


async def mensaje(update: Update, _: ContextTypes.DEFAULT_TYPE):
    texto = (update.message.text or "").strip()
    if not texto:
        return
    if len(texto) > 1000:
        await update.message.reply_text("Tu mensaje es muy largo. Resúmelo en menos de 1.000 caracteres.")
        return
    parar = asyncio.Event()
    tarea = asyncio.create_task(mantener_escribiendo(update.effective_chat, parar))
    try:
        # responder() es síncrono (llamadas HTTP bloqueantes): se ejecuta en otro hilo
        # para que el bot siga atendiendo a otros usuarios mientras tanto.
        respuesta, traza = await asyncio.to_thread(responder, texto, update.effective_chat.id)
        log.info("chat=%s tipo=%s fuente=%s %.1fs", update.effective_chat.id, traza["tipo_final"],
                 traza["decision"]["fuente"], traza["latencia_s"])
    except Exception:
        log.exception("Error respondiendo")
        respuesta = "Tuve un problema procesando tu pregunta. Intenta de nuevo en unos segundos."
    finally:
        parar.set()
        await tarea
    for i in range(0, len(respuesta), LIMITE_TELEGRAM):
        await update.message.reply_text(respuesta[i:i + LIMITE_TELEGRAM])


def main():
    if not config.TELEGRAM_TOKEN:
        raise SystemExit("Falta TELEGRAM_TOKEN en el archivo .env")
    app = Application.builder().token(config.TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler(["start", "ayuda"], inicio))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, mensaje))
    log.info("InfraBot iniciado (long polling). Recuperación=%s · few-shot=%s · banco=%s",
             config.RECUPERACION, config.FEWSHOT_MODO, config.USAR_BANCO)
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
