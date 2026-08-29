"""
Initial template for this file was provided by Kyrpton - https://github.com/kkrypt0nn
"""

import datetime as dt
import logging
import os
import platform
import random
from datetime import datetime, timedelta
from pathlib import Path

import aiosqlite
import anyio
import discord
from dateutil import parser
from discord.ext import commands, tasks
from discord.ext.commands import Context
from dotenv import load_dotenv

from utils import ai

# from database import DatabaseManager

_ = load_dotenv()

intents = discord.Intents.default()
intents.dm_messages = True
intents.dm_reactions = True
intents.emojis = True
intents.emojis_and_stickers = True
intents.guild_messages = True
intents.guild_reactions = True
intents.guild_scheduled_events = True
intents.guild_typing = True
intents.guilds = True
intents.integrations = True
intents.invites = True
intents.messages = (
    True  # `message_content` is required to get the content of the messages
)
intents.reactions = True
intents.typing = True
intents.voice_states = True
intents.webhooks = True

# Privileged Intents (Needs to be enabled on developer portal of Discord), please use them only if you need them:
intents.members = True  # required for ono_reaction_remove
intents.message_content = True

GUILD_ID = discord.Object(11322921164317917194)
# Setup both of the loggers


class LoggingFormatter(logging.Formatter):
    # Colors
    black:str = "\x1b[30m"
    red:str = "\x1b[31m"
    green:str = "\x1b[32m"
    yellow:str = "\x1b[33m"
    blue:str = "\x1b[34m"
    gray:str = "\x1b[38m"
    # Styles
    reset:str = "\x1b[0m"
    bold:str = "\x1b[1m"

    COLORS = {
        logging.DEBUG: gray + bold,
        logging.INFO: blue + bold,
        logging.WARNING: yellow + bold,
        logging.ERROR: red,
        logging.CRITICAL: red + bold,
    }

    def format(self, record):
        log_color = self.COLORS[record.levelno]
        format = "(black){asctime}(reset) (levelcolor){levelname:<8}(reset) (green){name}(reset) {message}"
        format = format.replace("(black)", self.black + self.bold)
        format = format.replace("(reset)", self.reset)
        format = format.replace("(levelcolor)", log_color)
        format = format.replace("(green)", self.green + self.bold)
        formatter = logging.Formatter(format, "%Y-%m-%d %H:%M:%S", style="{")
        return formatter.format(record)


logger = logging.getLogger("discord_bot")
logger.setLevel(logging.INFO)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setFormatter(LoggingFormatter())
# File handler
file_handler = logging.FileHandler(filename="discord.log", encoding="utf-8", mode="w")
file_handler_formatter = logging.Formatter(
    "[{asctime}] [{levelname:<8}] {name}: {message}", "%Y-%m-%d %H:%M:%S", style="{"
)
file_handler.setFormatter(file_handler_formatter)

# Add the handlers
logger.addHandler(console_handler)
logger.addHandler(file_handler)


class DiscordBot(commands.Bot):
    def __init__(self) -> None:
        super().__init__(
            command_prefix=commands.when_mentioned_or(os.getenv("PREFIX")),
            intents=intents,
            help_command=None,
        )
        """
        This creates custom bot variables so that we can access these variables in cogs more easily.

        For example, The logger is available using the following code:
        - self.logger # In this class
        - bot.logger # In this file
        - self.bot.logger # In cogs
        """
        self.logger: logging.Logger = logger
        self.database_conn: aiosqlite.Connection|None = None
        self.bot_prefix: str|None = os.getenv("PREFIX")
        self.invite_link: str|None = os.getenv("INVITE_LINK")

    async def init_db(self) -> None:
        db_path = Path(__file__).parent / "database/database.db"
        async with aiosqlite.connect(db_path, isolation_level=None) as db:
            async with await anyio.open_file(
                f"{Path(__file__).parent}/database/schema.sql", encoding="utf-8"
            ) as file:
                file_content: str = await file.read()
                await db.executescript(file_content)

    async def load_cogs(self) -> None:
        """
        The code in this function is executed whenever the bot will start.
        """
        # for file in os.listdir(f"{os.path.realpath(os.path.dirname(__file__))}/cogs"):
        cogs_dir = Path(__file__).parent / "cogs"
        for cog in cogs_dir.glob("*.py"):
            extension = (
                cog.stem
            )  # since extensions need dot qualified path like pyhton imports
            try:
                await self.load_extension(f"cogs.{extension}")
                self.logger.info(f"Loaded extension '{extension}'")
            except Exception as e:
                exception = f"{type(e).__name__}: {e}"
                self.logger.error(f"Failed to load extension {extension}\n{exception}")

    @tasks.loop(time=dt.time(19, 0, 0))
    async def hw_task(self) -> None:
        """
        Send home-work remainder.
        """
        bct = discord.utils.get(bot.guilds, name="BCT-081")
        mine = discord.utils.get(bot.guilds, name="mine :D")
        hw_channel = discord.utils.get(mine.channels, name="homework-reminder")
        rows = await self.database_conn.execute(
            "SELECT * FROM homework ORDER BY date DESC"
        )

        async with rows as cursor:
            result = await cursor.fetchall()
            hws = []
            for row in result:
                hws.append(row)

        if len(hws) == 0:
            embed = discord.Embed(
                title="No Homeworks For Today",
                description="Enjoy everyone!",
                color=discord.Color.green(),
            )
            hw_channel.send(embed=embed)
            return

        for row in hws:
            temp_dt = parser.parse(row[0]) - datetime.now()
            if temp_dt <= timedelta(0):
                continue
            print_dt = parser.parse(row[0]).strftime("%a %d %b %Y, %I:%M%p")
            embed = discord.Embed(
                title="Homework Reminder", color=discord.Color.yellow()
            )
            embed.add_field(name="Subject", value=row[1], inline=False)
            embed.add_field(name="Description", value=row[3], inline=False)
            embed.add_field(name="Deadline", value=print_dt, inline=False)
            embed.set_footer(text=f"You have ~{temp_dt.days} days left.")
            await hw_channel.send(embed=embed)

    @tasks.loop(minutes=1.0)
    async def status_task(self) -> None:
        """
        Setup the game status task of the bot.
        """
        statuses = ["with you!", "with humans!"]
        await self.change_presence(activity=discord.Game(random.choice(statuses)))

    @status_task.before_loop
    async def before_status_task(self) -> None:
        """
        Before starting the status changing task, we make sure the bot is ready
        """
        await self.wait_until_ready()

    async def setup_hook(self) -> None:
        """
        This will just be executed when the bot starts the first time.
        """
        self.logger.info(f"Logged in as {self.user.name}")
        self.logger.info(f"discord.py API version: {discord.__version__}")
        self.logger.info(f"Python version: {platform.python_version()}")
        self.logger.info(
            f"Running on: {platform.system()} {platform.release()} ({os.name})"
        )
        self.logger.info("-------------------")

        await self.init_db()
        self.database_conn = await aiosqlite.connect(
            f"{Path(__file__).parent}/database/database.db",
            isolation_level=None
        )
        await self.load_cogs()

        self.tree.copy_global_to(guild=GUILD_ID)
        await self.tree.sync()
        self.status_task.start()
        self.hw_task.start()

    async def on_message(self, message: discord.Message) -> None:
        """
        The code in this event is executed every time someone sends a message, with or without the prefix

        :param message: The message that was sent.
        """

        if message.author == self.user or message.author.bot:
            return

        ctx = await self.get_context(message)
        if ctx.valid:
            await self.process_commands(message)
            return

        if self.user.mentioned_in(message):
            async with message.channel.typing():
                await ai.ai(message, self.database_conn)

    async def on_command_completion(self, context: Context) -> None:
        """
        The code in this event is executed every time a normal command has been *successfully* executed.

        :param context: The context of the command that has been executed.
        """
        full_command_name = context.command.qualified_name
        split = full_command_name.split(" ")
        executed_command = str(split[0])
        if context.guild is not None:
            self.logger.info(
                f"Executed {executed_command} command in {context.guild.name} (ID: {context.guild.id}) by {context.author} (ID: {context.author.id})"
            )
        else:
            self.logger.info(
                f"Executed {executed_command} command by {context.author} (ID: {context.author.id}) in DMs"
            )

    async def on_command_error(self, context: Context, error) -> None:
        """
        The code in this event is executed every time a normal valid command catches an error.

        :param context: The context of the normal command that failed executing.
        :param error: The error that has been faced.
        """
        if isinstance(error, commands.CommandOnCooldown):
            minutes, seconds = divmod(error.retry_after, 60)
            hours, minutes = divmod(minutes, 60)
            hours = hours % 24
            embed = discord.Embed(
                description=f"**Please slow down** - You can use this command again in {f'{round(hours)} hours' if round(hours) > 0 else ''} {f'{round(minutes)} minutes' if round(minutes) > 0 else ''} {f'{round(seconds)} seconds' if round(seconds) > 0 else ''}.",
                color=0xE02B2B,
            )
            await context.send(embed=embed)
        elif isinstance(error, commands.NotOwner):
            embed = discord.Embed(
                description="You are not the owner of the bot!", color=0xE02B2B
            )
            await context.send(embed=embed)
            if context.guild:
                self.logger.warning(
                    f"{context.author} (ID: {context.author.id}) tried to execute an owner only command in the guild {context.guild.name} (ID: {context.guild.id}), but the user is not an owner of the bot."
                )
            else:
                self.logger.warning(
                    f"{context.author} (ID: {context.author.id}) tried to execute an owner only command in the bot's DMs, but the user is not an owner of the bot."
                )
        elif isinstance(error, commands.MissingPermissions):
            embed = discord.Embed(
                description="You are missing the permission(s) `"
                + ", ".join(error.missing_permissions)
                + "` to execute this command!",
                color=0xE02B2B,
            )
            await context.send(embed=embed)
        elif isinstance(error, commands.BotMissingPermissions):
            embed = discord.Embed(
                description="I am missing the permission(s) `"
                + ", ".join(error.missing_permissions)
                + "` to fully perform this command!",
                color=0xE02B2B,
            )
            await context.send(embed=embed)
        elif isinstance(error, commands.MissingRequiredArgument):
            embed = discord.Embed(
                title="Error!",
                # We need to capitalize because the command arguments have no capital letter in the code and they are the first word in the error message.
                description=str(error).capitalize(),
                color=0xE02B2B,
            )
            await context.send(embed=embed)
        else:
            raise error


bot = DiscordBot()
bot.run(os.getenv("TOKEN"))
