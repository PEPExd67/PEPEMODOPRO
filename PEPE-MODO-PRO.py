import discord
from discord.ext import commands, tasks
import json
import os
import random
import logging
from flask import Flask
from threading import Thread

# Desactivar los logs excesivos de Flask para mantener limpia la consola de Render
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

# ==========================================
# 1. SERVIDOR DE MANTENIMIENTO (KEEP-ALIVE)
# ==========================================
app = Flask('')

@app.route('/')
def home():
    return "✅ NÚCLEO PEPE-MODO-PRO ONLINE - 24/7 OPERATIONAL"

def run():
    # Render asigna dinámicamente el puerto mediante la variable de entorno PORT
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run)
    t.daemon = True
    t.start()

# ==========================================
# 2. GESTIÓN DE DATOS (JSON)
# ==========================================
DATA_FILE = "pepeland_data.json"

class GestionDatos:
    def __init__(self):
        self.memoria = self._cargar()

    def _cargar(self):
        if not os.path.exists(DATA_FILE):
            return {}
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️ Error al cargar JSON (posiblemente vacío o corrupto): {e}")
            return {}

    def sincronizar(self):
        try:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.memoria, f, indent=4, ensure_ascii=False)
            print("💾 Base de datos sincronizada con éxito.")
        except Exception as e:
            print(f"❌ Error al guardar datos: {e}")

    def obtener_perfil(self, uid):
        uid = str(uid)
        if uid not in self.memoria:
            self.memoria[uid] = {"xp": 0, "nivel": 1, "mensajes": 0}
        return self.memoria[uid]

# ==========================================
# 3. LÓGICA Y COMANDOS DEL BOT
# ==========================================
class PepeModoPro(commands.Bot):
    def __init__(self):
        intents = discord.Intents.all()
        super().__init__(command_prefix='!', intents=intents, help_command=None)
        self.db = GestionDatos()

    async def setup_hook(self):
        """
        El mejor lugar en discord.py v2.0+ para iniciar tareas repetitivas.
        Evita que la tarea intente iniciarse varias veces si el bot sufre micro-desconexiones.
        """
        self.auto_save.start()

    async def on_ready(self):
        # Nombre del bot visible en Discord
        await self.change_presence(activity=discord.Game(name="PEPE-MODO-PRO 🧠"))
        print(f"\n==========================================")
        print(f"🤖 PEPE-MODO-PRO CONECTADO Y CORRIENDO 24/7")
        print(f"==========================================\n")

    async def on_message(self, message):
        if message.author.bot: 
            return
            
        p = self.db.obtener_perfil(message.author.id)
        
        # Subida de nivel y XP
        p["mensajes"] += 1
        p["xp"] += random.randint(10, 25)
        
        # Fórmula de nivel
        if p["xp"] >= (p["nivel"] * 100):
            p["nivel"] += 1
            p["xp"] = 0
            try:
                await message.channel.send(f"🎉 ¡Felicidades {message.author.mention}! Has subido al **Nivel {p['nivel']}** en PEPE-MODO-PRO.")
            except discord.Forbidden:
                pass # Evita caídas si el bot no tiene permisos en ese canal específico
            
        await self.process_commands(message)

    @tasks.loop(minutes=2)
    async def auto_save(self): 
        self.db.sincronizar()

# ==========================================
# 4. LANZAMIENTO
# ==========================================
bot = PepeModoPro()
TOKEN = os.getenv('DISCORD_TOKEN')

@bot.command()
async def perfil(ctx):
    p = bot.db.obtener_perfil(ctx.author.id)
    embed = discord.Embed(title="💳 ESTADO DE USUARIO - PEPE-MODO-PRO", color=0x00ffcc)
    embed.set_thumbnail(url=ctx.author.display_avatar.url)
    embed.add_field(name="Nivel", value=f"⭐ `{p['nivel']}`", inline=True)
    embed.add_field(name="Mensajes", value=f"💬 `{p['mensajes']}`", inline=True)
    embed.add_field(name="Progreso XP", value=f"📊 `{p['xp']}/{p['nivel'] * 100}`", inline=False)
    await ctx.send(embed=embed)

@bot.command()
@commands.is_owner()
async def soy_el_pepe(ctx):
    p = bot.db.obtener_perfil(ctx.author.id)
    p["nivel"] = 99999
    await ctx.send("🔱 **PEPE-MODO-PRO: NIVEL DEIDAD ACTIVADO.**")

if __name__ == "__main__":
    if TOKEN:
        keep_alive()  # Levanta el servidor Flask para Render
        bot.run(TOKEN)
    else:
        print("❌ ERROR CRÍTICO: No se encontró la variable de entorno DISCORD_TOKEN.")
