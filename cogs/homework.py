import asyncio
import re
from datetime import datetime, timedelta
from time import strptime

import aiosqlite
import discord
from dateutil import parser
from discord import app_commands, ui, utils
from discord.ext import commands, tasks
from discord.ext.commands import Context


class GroupDropDown(ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="A"),
            discord.SelectOption(label="B"),
            discord.SelectOption(label="Both"),
        ]

        super().__init__(
            placeholder="Choose the group homework is for:",
            options=options,
            required=False,
        )


class HWForm(ui.Modal, title="Set Reminder For Homework"):
    subject = discord.ui.Label(
        text="Subject",
        component=ui.TextInput(style=discord.TextStyle.short, placeholder="Ex: DSA"),
    )
    date = discord.ui.Label(
        text="Date",
        component=ui.TextInput(style=discord.TextStyle.short, placeholder="2026/2/14"),
    )
    time = discord.ui.Label(
        text="time",
        component=ui.TextInput(style=discord.TextStyle.short, placeholder="13:12:04"),
    )
    party = discord.ui.Label(text="Group", component=GroupDropDown())
    description = ui.Label(
        text="Description",
        component=ui.TextInput(style=discord.TextStyle.paragraph),
    )

    async def on_submit(self, interaction: discord.Interaction) -> None:
        self.interaction = interaction
        self.subject = str(
            self.subject.component.value
        )  # for some unknown reson str(self.subject) isn't auto sending value
        self.date = str(self.date.component.value)
        self.time = str(self.time.component.value)
        self.party = str(self.party.component.values[0])
        self.description = str(self.description.component.value)
        self.stop()


class Homework(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.conn: aiosqlite.Connection = bot.database_conn
        self._sleep_task = None

    # @tasks.loop(seconds=self.remaining_time.seconds())
    # async def reminder_task(self):

    # @reminder_task.before_loop
    # async def before_reminder_task(self) -> None:
    #     tasks = await self.conn.execute("SELECT * FROM homework ORDER BY date ASC LIMIT 1").fetchall()
    #     if len(tasks) == 0:
    #         self.reminder_task.cancel()
    #         return
    #     await self.wait_until_ready()
    #     current = datetime.now()
    #     self.remaining_time = current - parser.parse(tasks[0][1])

    @app_commands.command(
        name="set-homework", description="Set a reminder for homework"
    )
    async def setHomework(self, interaction: discord.Interaction) -> None:
        hw = HWForm()
        await interaction.response.send_modal(hw)
        await hw.wait()

        interaction = hw.interaction
        fail_embed = discord.Embed(
            title="Failed to set reminder",
            description="Invalid date time format.",
            color=discord.Color.red(),
        )
        fail_embed.set_author(
            name=interaction.user.name,
            icon_url=interaction.user.avatar,
        )
        # date, time = re.split(r"\:|\/|\s", x for x in [hw.date, hw.time])
        # date = "-".join(date)
        # time = ':'.join(time)

        try:
            date = parser.parse(hw.date).date()
            time = parser.parse(hw.time).time()
            dt = datetime.combine(date, time)
        except Exception as e:
            fail_embed.description = str(e)
            await interaction.response.send_message(embed=fail_embed)
            return

        current = datetime.now()
        remaining = dt - current
        if remaining <= timedelta(0):
            fail_embed.description = "Cannot set reminder for past."
            await interaction.response.send_message(embed=fail_embed)
            return

        store_dt = dt.strftime("%Y-%m-%d %H:%M:%S")
        await self.conn.execute(
            "INSERT INTO homework VALUES (?, ?, ?, ?)",
            [store_dt, hw.subject, hw.party, hw.description],
        )

        groupA = discord.utils.get(interaction.guild.roles, name="Group A")
        groupB = discord.utils.get(interaction.guild.roles, name="Group B")
        hw_channel = discord.utils.get(
            interaction.guild.channels, name="homework-reminder"
        )

        print_dt = dt.strftime("%a %d %b %Y, %I:%M%p")
        succ_embed = discord.Embed(
            title="Homework Reminder", color=discord.Color.yellow()
        )
        succ_embed.set_author(
            name=interaction.user.name, icon_url=interaction.user.avatar
        )
        succ_embed.add_field(name="Subject", value=hw.subject, inline=False)
        succ_embed.add_field(name="Description", value=hw.description, inline=False)
        succ_embed.add_field(name="Deadline", value=print_dt, inline=False)
        succ_embed.set_footer(text=f"You have ~{remaining.days} days left.")

        group_roles = {"A": groupA, "B": groupB}
        ping = group_roles.get(hw.party)

        content = ping.mention if ping is not None else "@everyone"
        await interaction.response.send_message(
            content=f"Reminder set for **{hw.subject}** -due {print_dt}."
        )
        await hw_channel.send(embed=succ_embed, content=content)

        while True:
            rows = await self.conn.execute(
                "SELECT * FROM homework ORDER BY date ASC LIMIT 1"
            )

            async with rows as cursor:
                result = await cursor.fetchall()
                hws = []
                for row in result:
                    hws.append(row)

            print(hws)
            if len(hws) == 0:
                return

            remaining_time = parser.parse(hws[0][0]) - datetime.now()

            if remaining_time <= timedelta(0):
                await self.conn.execute(
                    "DELETE FROM homework WHERE date = (?) AND subject = (?) AND description = (?)",
                    (hws[0][0], hws[0][1], hws[0][3]),
                )
                continue

            if self._sleep_task and not self._sleep_task.done():
                self._sleep_task.cancel()

            self._sleep_task = asyncio.create_task(
                asyncio.sleep(remaining_time.total_seconds())
            )

            try:
                await self._sleep_task
            except asyncio.CancelledError:
                return

            embed = discord.Embed(title="Deadline Reached", color=discord.Color.red())
            embed.add_field(name="Subject", value=hws[0][1], inline=False)
            embed.add_field(name="Description", value=hws[0][3], inline=False)
            embed.add_field(name="Was due at", value=hws[0][0], inline=False)
            embed.set_footer(text="Submission time is over! Hope everyone finshied it.")
            group_roles = {"A": groupA, "B": groupB}
            ping = group_roles.get(hws[0][2])

            content = ping.mention if ping is not None else "@everyone"
            await hw_channel.send(embed=embed, content=content)
            await self.conn.execute(
                "DELETE FROM homework WHERE date = (?) AND subject = (?) AND description = (?)",
                (hws[0][0], hws[0][1], hws[0][3]),
            )

        # await self.reminder_task.start()

    @app_commands.command(
        name="get-homework", description="Get the list of upcoming homewoks."
    )
    async def getHomework(self, interaction: discord.Interaction):
        # dsc order as the hw which is closet is showed at last, less scrolling
        hw_channel = discord.utils.get(
            interaction.guild.channels, name="homework-reminder"
        )
        rows = await self.conn.execute("SELECT * FROM homework ORDER BY date DESC")

        async with rows as cursor:
            result = await cursor.fetchall()
            hws = []
            for row in result:
                hws.append(row)

        print(hws)
        if len(hws) == 0:
            embed = discord.Embed(
                title="No Homeworks",
                description="Enjoy brave solider!",
                color=discord.Color.green(),
            )
            await interaction.response.send_message(embed=embed)
            return

        await interaction.response.send_message(
            content="Checkout #homework-reminder for homeworks."
        )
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


async def setup(bot) -> None:
    await bot.add_cog(Homework(bot))
