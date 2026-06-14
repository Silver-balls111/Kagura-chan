import os
from sys import prefix
from turtle import title

import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()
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


class FileConverter(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="To pdf", description="convert to pdf"),
            discord.SelectOption(label="To docx", description="convert to docx"),
            discord.SelectOption(label="To pptx", description="convert to pptx"),
        ]
        super().__init__(
            placeholder="Please choose a conversion type",
            min_values=1,
            max_values=1,
            options=options,
        )

    async def callback(self, interaction: discord.Interaction):
        if self.values[0] == "To pdf":
            await interaction.response.send_message("Converted to pdf")
        elif self.values[0] == "To docx":
            await interaction.response.send_message("Converted to docx")
        else:
            await interaction.response.send_message("Converted to pptx")


class FileConverterView(discord.ui.View):
    def __init__(self):
        super().__init__()
        self.add_item(FileConverter())


@client.tree.command(
    name="converter", description="convert different file types", guild=GUILD_ID
)
async def fileConverter(interaction: discord.Interaction):
    await interaction.response.send_message(view=FileConverterView())


@client.tree.command(name="hello", description="say hello", guild=GUILD_ID)
async def sayHello(interaction: discord.Interaction):
    await interaction.response.send_message("hello there")


class View(discord.ui.View):
    @discord.ui.button(label="Click me", style=discord.ButtonStyle.red)
    async def button_callback(self, button, interaction):
        await button.response.send_message("Click me button was clicked")


@client.tree.command(name="button", description="create a button", guild=GUILD_ID)
async def my_button(interaction: discord.Interaction):
    await interaction.response.send_message(view=View())


@client.tree.command(name="embed", description="embed demo", guild=GUILD_ID)
async def embed_test(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Test title",
        url="https://www.youtube.com/",
        description="Test description",
        color=discord.Color.red(),
    )
    embed.set_thumbnail(
        url="https://img.freepik.com/free-photo/3d-abstract-wave-pattern-background_53876-104422.jpg"
    )
    embed.add_field(name="test field 1", value="test descpr", inline=False)
    embed.add_field(name="test field 2", value="test descpr", inline=False)

    await interaction.response.send_message(embed=embed)


client.run(os.getenv("TOKEN"))
