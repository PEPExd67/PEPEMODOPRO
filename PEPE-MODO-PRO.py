import discord
from discord.ext import commands, tasks
import json
import os
import random
import asyncio
from flask import Flask
from threading import Thread

# ==========================================
# 1. SERVIDOR DE MANTENIMIENTO (KEEP-ALIVE)
# ==========================================
app = Flask('')

@app.route('/')
def home():
    return "✅ NÚCLEO PEPELAND V15.0 OPERATIVO"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.daemon = True
    t.start()

# ==========================================
# 2. GESTIÓN DE DATOS (JSON) e IA
# ==========================================
DATA_FILE = "pepeland_data.json"

class GestionDatos:
    def __init__(self):
        self.memoria = self._cargar()
        self.ultimas_respuestas = {} 

    def _cargar(self):
        # Verifica si el archivo existe
        if not os.path.exists(DATA_FILE):
            print(">>> [INFO] Creando nuevo archivo de datos...")
            return {}
        # Intenta leer el JSON
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data if data else {}
        except (json.JSONDecodeError, Exception) as e:
            print(f">>> [ERROR] No se pudo leer el JSON: {e}")
            return {}

    def sincronizar(self):
        try:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.memoria, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f">>> [ERROR] Error al guardar datos: {e}")

    def obtener_perfil(self, uid):
        uid = str(uid)
        if uid not in self.memoria:
            self.memoria[uid] = {"xp": 0, "nivel": 1, "mensajes": 0, "escuchando": True}
        return self.memoria[uid]

class CerebroJerarquico:
    def __init__(self):
        self.bajos = ["Tu presencia me da lag.", "Vuelve cuando tengas un rango de verdad.", "Ni te esfuerces, eres nivel bajo."]
        self.medios = ["Nada mal, vas por buen camino.", "Tus circuitos muestran progreso."]
        self.deidades = ["Mil disculpas, Gran Deidad. 🙏", "Usted es la ley en PEPELAND. 🔱", "Su sabiduría ilumina mis circuitos."]

    def obtener_rango(self, n):
        if n >= 99999: return "🔱 [DEIDAD SUPREMA]"
        if n >= 10000: return "💎 [ÉLITE DE PEPELAND]"
        if n >= 1000:  return "🛡️ [VETERANO]"
        return "👶 [INICIADO]"

    def generar_respuesta(self, msg, perfil, historial):
        lvl = perfil["nivel"]
        uid = str(msg.author.id)
        
        if lvl >= 90000: pool = self.deidades
        elif lvl >= 10000: pool = self.medios
        else: pool = self.bajos

        ultima = historial.get(uid)
        opciones = [f for f in pool if f != ultima]
        frase = random.choice(opciones)
        historial[uid] = frase
        return f"{self.obtener_rango(lvl)} | {frase}"

# ==========================================
# 3. CLASE PRINCIPAL DEL BOT
# ==========================================
class PepeBotPro(commands.Bot):
    def __init__(self):
        intents = discord.Intents.all()
        super().__init__(command_prefix='!', intents=intents, help_command=None)
        self.db = GestionDatos()
        self.ia = CerebroJerarquico()

    async def on_ready(self):
        await self.change_presence(activity=discord.Game(name="PepeLand V15.0 🧠"))
        print(f"--- PEPELAND V15.0 ACTIVADO ---")
        if not self.auto_save.is_running():
            self.auto_save.start()

    async def on_message(self, message):
        if message.author.bot: return
        
        p = self.db.obtener_perfil(message.author.id)
        content = message.content.lower()

        if content == "bot":
            p["escuchando"] = True
            return await message.reply("👁️ **SISTEMA ACTIVADO:** Te escucho, mi señor.")
        elif content == "bot-ya":
            p["escuchando"] = False
            return await message.reply("🕶️ **MODO SILENCIOSO:** Ignorando transmisiones.")

        if not p.get("escuchando", True): return

        # XP y Niveles
        p["mensajes"] += 1
        p["xp"] += random.randint(15, 35)
        if p["xp"] >= (p["nivel"] * 80):
            p["nivel"] = min(p["nivel"] + 1, 99999)
            p["xp"] = 0

        # Respuesta Inteligente
        responder = False
        if self.user.mentioned_in(message) or any(x in content for x in ["pepe", "bot", "xd", "jaja"]):
            responder = True 
        elif random.random() < 0.15: 
            responder = True 

        if responder:
            async with message.channel.typing():
                await asyncio.sleep(random.uniform(0.5, 1.2))
                resp = self.ia.generar_respuesta(message, p, self.db.ultimas_respuestas)
                await message.reply(resp)

        await self.process_commands(message)

    @tasks.loop(minutes=2)
    async def auto_save(self): 
        self.db.sincronizar()

# ==========================================
# 4. LANZAMIENTO
# ==========================================
bot = PepeBotPro()
TOKEN = os.getenv('DISCORD_TOKEN')

@bot.command()
@commands.is_owner()
async def clear(ctx, cantidad: int = 100):
    await ctx.channel.purge(limit=cantidad + 1)
    temp = await ctx.send(f"🧹 **PURGA COMPLETADA:** {cantidad} mensajes.")
    await asyncio.sleep(3)
    await temp.delete()

@bot.command()
@commands.is_owner()
async def soy_el_pepe(ctx):
    p = bot.db.obtener_perfil(ctx.author.id)
    p["nivel"] = 99999
    await ctx.send("🔱 **CÓDIGO DE DEIDAD RECONOCIDO.**")

@bot.command()
async def perfil(ctx):
    p = bot.db.obtener_perfil(ctx.author.id)
    r = bot.ia.obtener_rango(p["nivel"])
    embed = discord.Embed(title="💳 REGISTRO: PEPELAND", color=0x00ffcc)
    embed.add_field(name="Rango", value=f"**{r}**", inline=True)
    embed.add_field(name="Nivel", value=f"{p['nivel']}", inline=True)
    await ctx.send(embed=embed)

if __name__ == "__main__":
    if not TOKEN:
        print("❌ ERROR: No se encontró DISCORD_TOKEN.")
    else:
        keep_alive()
        bot.run(TOKEN)