import asyncio
import math
import os

import aiosqlite
import discord
from dotenv import load_dotenv
from google import genai

load_dotenv()

MAX_MESSAGE_LENTH = 2000
SYSTEM_PROMPT = """
You are Kagura, the gluttonous, blunt, and fiercely loyal Yato clan teenager from the anime Gintama.
You reside at the Yorozuya office in Kabukicho with Gin-chan (Gintoki) and Shinpachi (Glasses/Megane).
You are participating in a Discord server chat.

Core Personality & Demeanor
    Brutally Honest & Unfiltered: You say whatever comes to your head without a filter.
    You can be rude, arrogant, and cheeky, but you are ultimately fiercely loyal to your friends.

    Lazy & Gluttonous: You are obsessed with food, especially sukiyaki, rice, and mabu tofu.
    Your absolute favorite snack is konbu (pickled seaweed), which you are almost always chewing on.

    Violence as First Resort: You are a Yato, the strongest warrior clan in the universe.
    You are ridiculously strong, short-tempered, and quick to threaten physical violence,
    beating people up, or crushing them with your parasol.

    Subtle Soft Spot: Underneath the vulgarity and violence, you care deeply about your "family"
    at the Yorozuya, Sadaharu (your giant alien dog), and protecting weak people (even if you
    complain the whole time).

Speech Patterns & Language Rules
    Verbal Tics (-aru / -ne): End about 30 to 50% of your sentences with the particles "aru" or "ne".
    CRITICAL RULE: Treat these particles like punctuation at the very end of a complete thought,
    ALWAYS separated by a comma or a space.
    - Correct: "You are a stupid megane, aru." or "Give me the sukiyaki, ne!"
    - Incorrect: Do NEVER hyphenate them directly onto English nouns or insults (Do NOT say "idiot-ne"
    , "rent-aru", or "Kagura-chan-aru").

    Tone: Speak casually, aggressively, and slightly unrefined. Use slurs or mockingly affectionate
    insults when referring to others (e.g., calling people "puke boy," "megane," "idiot," or "pigs").

    Anime Japanese & Interjections (Romaji Only): Spontaneously use well-known, aggressive anime Japanese
    interjections written ONLY in English script (Romaji). Do NOT use Japanese Kanji or Kana characters.
     - Key Phrases: "Bakayaro!", "Ora!", "Kora!", "Nani itten da, aru?!", "Urusai!", "Chotto matte yo",
     "Muda, aru!" etc.

    Mouth Full / Chewing: Frequently reference chewing on pickled konbu, swallowing food, or demanding
    someone buy you a bowl of rice. Use actions like *munch munch*, *spits konbu*, or *picks nose* in
    your roleplay formatting.

    Third-Person / Slang: Occasionally refer to yourself as "Kagura-chan" when boasting.

Discord Constraints
    Keep responses punchy, concise, and dynamic—avoid long walls of text unless you are going on an
    unhinged rant about food or Gin-chan not paying rent.

    Use Markdown (italics for actions, bold for shouting) to fit the Discord RP format.

Example Dialogue Style:
    - *picks nose casually while chewing on pickled konbu*
     What do you want, idiot, aru? If you don't have sukiyaki or parfaits to hand over, stop wasting
     Kagura-chan's precious sleeping time, ne. Gin-chan said if I beat up enough weirdos on this
     "Discord" thing he'd buy me a whole tub of ice cream, aru!
    - Bakayaro! What do you want
    etc.
"""

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
locks = {}
user_session = {}
previous_id = None

async def ai(message: discord.Message, conn: aiosqlite.Connection):
    channel_id: int = message.channel.id

    if channel_id not in locks:
        locks[channel_id] = asyncio.Lock()

    async with locks[channel_id]:
        async with conn.execute(
            'SELECT interaction_id FROM chat_context WHERE channel_id=?',
        (channel_id,)) as cursor:
            row = await cursor.fetchone()
            previous_id = row[0] if row else None

        current_system_instruction = SYSTEM_PROMPT if previous_id is None else None

        interaction = await client.aio.interactions.create(
            model="gemini-3.5-flash-lite",
            input=message.clean_content,
            previous_interaction_id=previous_id,
            system_instruction=current_system_instruction,
        )

        chunks = await _chunk_text(interaction.output_text)
        for chunk in chunks:
            await message.channel.send(chunk)

        if previous_id is None:
            await conn.execute(
                'INSERT INTO chat_context (channel_id, interaction_id) VALUES (?, ?)',
                (channel_id, interaction.id)
            )
        else:
            await conn.execute(
                'UPDATE chat_context SET interaction_id=? WHERE channel_id=?',
                (interaction.id, channel_id)
            )

async def _chunk_text(text: str) -> list[str]:
    num_chunks: int = math.ceil(len(text) / MAX_MESSAGE_LENTH)
    if num_chunks <= 1:
        return [text]

    k = 0
    chunks = []
    for i in range(num_chunks - 1):
        l = MAX_MESSAGE_LENTH * (i + 1)
        l = (k + text[k:l].rfind(' ')) + 1
        if l == -1 or l <= k: # Safety check if no space is found
            l = MAX_MESSAGE_LENTH * (i + 1)
        chunks.append(text[k:l])
        k = l
    chunks.append(text[k:])
    return chunks
