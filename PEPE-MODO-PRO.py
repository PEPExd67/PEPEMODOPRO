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
# Render necesita ver actividad en un puerto para no suspender el proceso
app = Flask('')

@app.route('/')
def home():
    return "✅ NÚCLEO PEPELAND V15.0 ONLINE"

def run():
    # Render asigna automáticamente un puerto, pero el 8080 es el estándar de escucha
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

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
        if not os.path.exists(DATA_FILE):
            return {}
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}

    def sincronizar(self):
        try:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.memoria, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error al guardar: {e}")

    def obtener_perfil(self, uid):
        uid = str(uid)
        if uid not in self.memoria:
            self.memoria[uid] = {"xp": 0, "nivel": 1, "mensajes": 0, "escuchando": True}
        return self.memoria[uid]

# ==========================================
# 3. LÓGICA Y COMANDOS
# ==========================================
class PepeBotPro(commands.Bot):
    def __init__(self):
        intents = discord.Intents.all()
        super().__init__(command_prefix='!', intents=intents, help_command=None)
        self.db = GestionDatos()

    async def on_ready(self):
        await self.change_presence(activity=discord.Game(name="PepeLand V15.0 🧠"))
        if not self.auto_save.is_running():
            self.auto_save.start()
        print(f"--- {self.user.name} CONECTADO ---")

    async def on_message(self, message):
        if message.author.bot: return
        p = self.db.obtener_perfil(message.author.id)
        
        # Subida de nivel y XP
        p["mensajes"] += 1
        p["xp"] += random.randint(10, 25)
        if p["xp"] >= (p["nivel"] * 100):
            p["nivel"] += 1
            p["xp"] = 0
            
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
async def perfil(ctx):
    p = bot.db.obtener_perfil(ctx.author.id)
    embed = discord.Embed(title="💳 ESTADO DE USUARIO", color=0x00ffcc)
    embed.add_field(name="Nivel", value=p['nivel'])
    embed.add_field(name="Mensajes", value=p['mensajes'])
    await ctx.send(embed=embed)

@bot.command()
@commands.is_owner()
async def soy_el_pepe(ctx):
    p = bot.db.obtener_perfil(ctx.author.id)
    p["nivel"] = 99999
    await ctx.send("🔱 **NIVEL DEIDAD ACTIVADO.**")

if __name__ == "__main__":
    if TOKEN:
        keep_alive()
        bot.run(TOKEN)
