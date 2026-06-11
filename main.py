import discord
from discord import app_commands
from discord.ext import commands

# the intial class for the bot
# class Client(discord.Client):
#
#     async def on_ready(self):
#         print(f"Logged in as {self.user}!")

#     async def on_message(self, message):
#         if message.author == self.user:
#             return

#         if message.content.startswith("hello"):
#             await message.channel.send(f"hello there {message.author}!")

#     async def on_reaction_add(self, reaction, user):
#         if reaction.emoji == "👍":
#             print(f'reaction emoji string "{reaction.emoji}"')

#     async def on_reaction_remove(self, reaction, user):

#         print(f"at least it is registered event {reaction.count + 2}")
#         await reaction.message.channel.send(f"current reaction count {hash(reaction)}")
# client = Client(intents=intents)


class Client(commands.Bot):
    async def on_ready(self):
        # try block to force the bot to sync our slash commands
        try:
            guild = discord.Object(id=1322921164317917194)
            synced = await self.tree.sync(guild=guild)
            print(f"Synced {len(synced)} commands to guild {guild.id}")
        except Exception as e:
            print(f"Error: {e}")


intents = discord.Intents.default()
intents.message_content = True
intents.members = True  # required for on_reaction_remove

GUILD_ID = discord.Object(1322921164317917194)

client = Client(command_prefix="!", intents=intents)


@client.tree.command(name="?hello", description="say hello", guild=GUILD_ID)
async def sayHello(interaction: discord.Interaction):
    await interaction.response.send_message("hello there")


