import discord
from discord.ext import commands
import random

# 1. Permisos del bot
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.presences = True

bot = commands.Bot(command_prefix="!", intents=intents)

# LISTA NEGRA DE PALABRAS
PALABRAS_PROHIBIDAS = ['tonto', 'menso', 'estúpido', 'idiota']

# 2. Mensaje cuando el bot se enciende
@bot.event
async def on_ready():
    await bot.change_presence(activity=discord.Game(name="😎 Pasándola de chill en el sv"))
    print(f'¡Bot encendido al 100% como {bot.user}! Qué onda pa, ya andamos listos.')

# 3. Sistema de Bienvenida Automática
@bot.event
async def on_member_join(member):
    canal = discord.utils.get(member.guild.text_channels, name="general")
    if canal:
        mensaje = (
            f"¡Epaaa! 🎉 ¡Qué onda, {member.mention}! Qué bueno que te caes por acá al servidor.\n"
            f"Pásatela con madre, ponte cómodo y dale una leída a las reglas para evitar broncas. 🚀"
        )
        await canal.send(mensaje)

# 4. Filtro de Moderación y Respuestas automáticas
@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    texto = message.content.lower()

    # FILTRO AUTOMÁTICO DE PALABRAS PROHIBIDAS
    if any(palabra in texto for palabra in PALABRAS_PROHIBIDAS):
        await message.delete()
        await message.channel.send(f"⚠️ Parale ahí, {message.author.mention}. Tu mensaje se borró porque traías palabras que no van aquí. Llévala tranqui.")
        return

    # Si empieza con "!", dejamos que los comandos se encarguen abajo
    if message.content.startswith('!'):
        await bot.process_commands(message)
        return

    # RESPUESTA AL AZAR
    respuestas_casuales = [
        f"¡Te copio fuerte y claro, {message.author.mention}! ¿Qué se arma? 🤖",
        "¿Qué onda, pa? Aquí ando al pendiente de lo que pongan. 😎",
        f"Suena interesante lo que dices, {message.author.name}... Tira un `!ayuda` si me ocupas para algo. 🚀",
        "¡Ey! Recuerda que ando checando el chat, te estoy observando pero todo de chill. 👁️",
        "¡Jajaja qué buena onda, te la rifaste! 🤠",
        f"A ver, cuéntame más, {message.author.mention}, que ando bien atento. ✨"
    ]
    
    await message.channel.send(random.choice(respuestas_casuales))


# ========================================================
# SECCIÓN DE COMANDOS (Con "!")
# ========================================================

@bot.command()
async def ayuda(ctx):
    menu = (
        "**🤖 MENÚ DE COMANDOS (EL COMPA BOTPENTA) 🤖**\n\n"
        "**🛡️ MODERACIÓN (Solo para Admins/Mods):**\n"
        "`!limpiar [número]` -> Borra un buen de mensajes del chat en un parpadeo.\n"
        "`!kick @usuario [motivo]` -> Le da una patada a un miembro fuera del sv.\n"
        "`!ban @usuario [motivo]` -> Ban definitivo pa que no regrese.\n\n"
        "**🧮 CALCULADORA CHIDA:**\n"
        "`!calcular [operación]` -> Resuelve sumas (+), restas (-), multiplicaciones (*) y divisiones (/) reales.\n\n"
        "**🎲 ENTRETENIMIENTO:**\n"
        "`!dado` -> Lanza un dado de 6 caras a ver qué te cae.\n"
        "`!meme` -> Te manda un GIF chistoso pa pasar el rato.\n"
        "`!chiste` -> Te avienta un chiste de los buenos.\n"
        "`!pregunta [tu duda]` -> Pregúntame lo que sea y la bola 8 te dice si va o no va."
    )
    await ctx.send(menu)

@bot.command()
async def calcular(ctx, *, operacion=None):
    if operacion is None:
        await ctx.send("❌ Oye, ponme la cuenta que quieres que haga. Ejemplo: `!calcular 25 * 4`")
        return

    operacion_limpia = operacion.replace(" ", "")
    caracteres_validos = set("0123456789+-*/.()")
    if not set(operacion_limpia).issubset(caracteres_validos):
        await ctx.send("❌ Aguanta, solo me sé los símbolos normales de matemáticas (`+`, `-`, `*`, `/`) y números.")
        return

    try:
        resultado = eval(operacion_limpia)
        await ctx.send(f"🧮 **Operación:** `{operacion}`\n✨ **Resultado exacto:** `{resultado}`")
    except ZeroDivisionError:
        await ctx.send("❌ ¡No te la maks! No puedes dividir un número entre cero, carnal.")
    except Exception:
        await ctx.send("❌ Checa bien la cuenta porque se me hace que la escribiste medio rara.")

@bot.command()
@commands.has_permissions(manage_messages=True)
async def limpiar(ctx, cantidad: int):
    if cantidad < 1:
        await ctx.send("¡Tienes que borrar mínimo 1 mensaje, bro!")
        return
    borrados = await ctx.channel.purge(limit=cantidad + 1)
    await ctx.send(f"🗑️ ¡Listo! Limpié **{len(borrados) - 1}** mensajes del chat en caliente.", delete_after=3.0)

@bot.command()
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member, *, motivo=None):
    if motivo is None:
        motivo = "No se especificó la razón."
    await member.kick(reason=motivo)
    await ctx.send(f"👢 Al carajo, **{member.name}** fue expulsado. Razón: {motivo}")

@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, motivo=None):
    if motivo is None:
        motivo = "No se especificó la razón."
    await member.ban(reason=motivo)
    await ctx.send(f"🔨 ¡Se le dio el martillazo! **{member.name}** quedó baneado del sv. Razón: {motivo}")

@limpiar.error
@kick.error
@ban.error
async def admin_errors(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ Nones, carnal. No tienes los permisos en este servidor para usar comandos de admin.")

@bot.command()
async def dado(ctx):
    resultado = random.randint(1, 6)
    await ctx.send(f'🎲 ¡Te cayó un: **{resultado}**!')

@bot.command()
async def meme(ctx):
    enlace_gif = "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExbWdtcm9kYndpeWp0N2ptNDN5Y293bXp3NTh5bms3ZndpZnE0bXN4ZSZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/3ntq5Fx77Z6UtD4KAW/giphy.gif"
    await ctx.send(enlace_gif)

@bot.command()
async def chiste(ctx):
    chistes = [
        "¿Qué le dice una impresora a otra? ¿Esa copia es tuya o es una impresión mía?",
        "¿Por qué los pájaros no usan Facebook? Porque ya tienen Twitter.",
        "¿Qué hace un perro con un taladro? Taladrando."
    ]
    await ctx.send(random.choice(chistes))

@bot.command()
async def pregunta(ctx, *, duda=None):
    if duda is None:
        await ctx.send("¡Aviéntame una pregunta bien pensada! Ejemplo: `!pregunta ¿voy a pasar el examen?`")
        return
    respuestas = ["Anótalo pa, totalmente seguro. 👌", "Mis fuentes dicen que sí, la verdad. 😎", "No cuentes con ello, carnal... 💀", "La neta, definitivamente NO. ❌"]
    await ctx.send(f'🔮 **Tu duda:** {duda}\n✨ **La bola mística dice:** {random.choice(respuestas)}')

from flask import Flask
import threading

app = Flask('')

@app.route('/')
def home():
    return "¡Bot en línea!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = threading.Thread(target=run)
    t.start()

keep_alive()

import os
bot.run(os.environ.get('DISCORD_TOKEN'))