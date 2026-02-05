import discord
from discord.ext import commands
import sqlite3
from config import TOKEN, DB_NAME

# Botun ön ekini (!) ve yetkilerini ayarlıyoruz
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

def araba_sorgula(max_butce):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Veritabanındaki boşluklu sütun isimleri için " " kullanıyoruz
    sorgu = """
        SELECT Make, Model, Year, Price, "Fuel Type" 
        FROM arabalar 
        WHERE Price <= ? 
        ORDER BY Price DESC 
        LIMIT 5
    """
    cursor.execute(sorgu, (max_butce,))
    sonuclar = cursor.fetchall()
    conn.close()
    return sonuclar

@bot.event
async def on_ready():
    print(f'Bot {bot.user.name} olarak göreve hazır!')

@bot.command()
async def araba(ctx, butce: int):
    # Kullanıcı komut gönderdiğinde burası çalışır
    oneriler = araba_sorgula(butce)
    
    if not oneriler:
        await ctx.send(f"Baktım ama {butce} birimine uygun araba bulamadım. ")
        return

    # Discord'da daha şık görünmesi için "Embed" (Zengin Mesaj) kullanıyoruz
    embed = discord.Embed(title="Bütçene Uygun Canavarlar", color=discord.Color.blue())
    
    for marka, model, yil, fiyat, yakit in oneriler:
        embed.add_field(
            name=f"{marka} {model} ({yil})", 
            value=f"Fiyat: {fiyat:,} | Yakıt: {yakit}", 
            inline=False
        )
    
    embed.set_footer(text="Araba Ustası Botu - Keyifli Sürüşler!")
    await ctx.send(embed=embed)

@araba.error
async def araba_error(ctx, error):
    if isinstance(error, commands.BadArgument):
        await ctx.send("Bütçeyi sayı olarak girmen lazım. Örn: !araba 500000")

bot.run(TOKEN)