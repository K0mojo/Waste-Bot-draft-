import discord
from discord.ext import commands
import requests
import pyttsx3
import random
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

voz = pyttsx3.init()

GIPHY_API_KEY = "ywmpyIIOmdJdr0wksKv30klWyMDKWskw"

@bot.event
async def on_ready():
    print(f"Bot conectado como {bot.user}")


@bot.command()
async def start(ctx):
    await ctx.send("¡Hola! Yo soy WasteBot, y te ayudare a reducir la contaminacion que produces (como tu huella de carbono [el cual sera determinado por un examen que te hara el bot] o pequeñas acciones que puedes hacer para minimizar el cambio climatico), e informarte acerca de las noticias nuevas del cambio climatico, y memes que hablen de la cambio climatico.")


@bot.command()
async def noticia(ctx):
    url = "https://www.sciencedaily.com/rss/all.xml"

    response = requests.get(url, timeout=15)

    if response.status_code != 200:
        await ctx.send("No se logró conectar con ScienceDaily. Intenta de nuevo por favor.")
        return

    datos = ET.fromstring(response.content)

    noticias = datos.findall(".//item")

    noticias_climaticas = []

    for noticia in noticias:
        titulo = noticia.findtext("title") or ""
        resumen = noticia.findtext("description") or ""

        texto = (titulo + " " + resumen).lower()

        if any(palabra in texto for palabra in [
            "climate change",
            "global warming",
            "greenhouse gas",
            "carbon emissions",
            "global temperature",
            "climate crisis"
        ]):
            noticias_climaticas.append(noticia)

    if not noticias_climaticas:
        await ctx.send("No se encontraron noticias relacionadas con el cambio climático. Intenta de nuevo más tarde.")
        return

    noticia = random.choice(noticias_climaticas)

    titulo = noticia.findtext("title")
    resumen = noticia.findtext("description")
    enlace = noticia.findtext("link")

    traduccion_titulo = requests.get(
        "https://api.mymemory.translated.net/get",
        params={
            "q": titulo,
            "langpair": "en|es"
        },
        timeout=15
    )

    traduccion_resumen = requests.get(
        "https://api.mymemory.translated.net/get",
        params={
            "q": resumen,
            "langpair": "en|es"
        },
        timeout=15
    )

    if traduccion_titulo.status_code != 200 or traduccion_resumen.status_code != 200:
        await ctx.send("No se logró traducir la noticia sobre el cambio climático. Intenta de nuevo por favor.")
        return

    titulo_espanol = traduccion_titulo.json()["responseData"]["translatedText"]

    resumen_espanol = traduccion_resumen.json()["responseData"]["translatedText"]

    await ctx.send(
        f"||NOTICIA SOBRE EL CAMBIO CLIMÁTICO||\n\n"
        f"🌍 **{titulo_espanol}**\n\n"
        f"{resumen_espanol}\n\n"
        f"Fuente original: {enlace}"
    )


@bot.command()
async def accion(ctx):
    url = "https://www.un.org/en/actnow/ten-actions"

    response = requests.get(
        url,
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=15
    )

    if response.status_code != 200:
        await ctx.send("No se logró conectar con la página de las Naciones Unidas. Intenta de nuevo por favor.")
        return

    pagina = BeautifulSoup(response.text, "html.parser")

    acciones = []

    for encabezado in pagina.find_all(["h2", "h3"]):
        titulo = encabezado.get_text(" ", strip=True)
        parrafo = encabezado.find_next("p")

        if parrafo:
            descripcion = parrafo.get_text(" ", strip=True)

            if len(descripcion) > 80:
                acciones.append((titulo, descripcion))

    if not acciones:
        await ctx.send("No se encontraron acciones ambientales en la página. Intenta de nuevo más tarde.")
        return

    titulo, accion = random.choice(acciones)

    traduccion_titulo = requests.get(
        "https://api.mymemory.translated.net/get",
        params={
            "q": titulo,
            "langpair": "en|es"
        },
        timeout=15
    )

    traduccion_accion = requests.get(
        "https://api.mymemory.translated.net/get",
        params={
            "q": accion,
            "langpair": "en|es"
        },
        timeout=15
    )

    if traduccion_titulo.status_code != 200 or traduccion_accion.status_code != 200:
        await ctx.send("No se logró traducir la acción ambiental. Intenta de nuevo por favor.")
        return

    titulo_espanol = traduccion_titulo.json()["responseData"]["translatedText"]

    accion_espanol = traduccion_accion.json()["responseData"]["translatedText"]

    await ctx.send(
        f"||PEQUEÑA ACCIÓN POR EL PLANETA||\n\n"
        f"🌱 **{titulo_espanol}**\n\n"
        f"{accion_espanol}\n\n"
        f"¡Cada pequeño cambio cuenta!\n\n"
        f"Fuente: https://www.un.org/en/actnow/ten-actions"
    )

    voz.say(titulo_espanol + ". " + accion_espanol)
    voz.runAndWait()


@bot.command()
async def meme(ctx):
    url = "https://api.giphy.com/v1/gifs/search"

    response = requests.get(
        url,
        params={
            "api_key": GIPHY_API_KEY,
            "q": "climate change meme",
            "limit": 25,
            "rating": "pg"
        },
        timeout=15
    )

    if response.status_code != 200:
        await ctx.send("No se pudieron encontrar memes ambientales. Intenta de nuevo más tarde.")
        return

    datos = response.json()
    memes = datos["data"]

    if not memes:
        await ctx.send("No se encontraron memes sobre el cambio climático.")
        return

    meme = random.choice(memes)

    imagen = meme["images"]["original"]["url"]
    enlace = meme["url"]

    embed = discord.Embed(
        title="🌍 ¡Ríete por el planeta!",
        description="Compartir conciencia ambiental también puede ser divertido. 🌱",
        color=discord.Color.green()
    )

    embed.set_image(url=imagen)
    embed.add_field(
        name="Fuente",
        value=f"[Ver GIF original]({enlace})",
        inline=False
    )

    await ctx.send(embed=embed)


bot.run("Token_de_su_bot_aqui")
