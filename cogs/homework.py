import asyncio
import re
from datetime import datetime, timedelta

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
        )


class HWForm(ui.Modal, title="Set Reminder For Homework"):
    subject = ui.Label(
        text="Subject",
        component=ui.TextInput(style=discord.TextStyle.short, placeholder="Ex: DSA"),
    )
    date = ui.Label(
        text="Date",
        component=ui.TextInput(
            style=discord.TextStyle.short, placeholder="2026-12-12", row=2
        ),
    )
    time = ui.Label(
        text="time",
        component=ui.TextInput(
            style=discord.TextStyle.short, placeholder="13:12:04", row=2
        ),
    )
    group = ui.Label(text="Group", component=GroupDropDown())
    description = ui.Label(
        text="Description",
        component=ui.TextInput(style=discord.TextStyle.paragraph, row=3),
    )

    async def on_submit(self, interaction: discord.Interaction) -> None:
        self.interaction = interaction
        self.subject = str(
            self.subject.component.value
        )  # for some unknown reson str(self.subject) isn't auto sending value
        self.date = str(self.date.component.value)
        self.time = str(self.time.component.value)
        self.group = str(self.group.component.values[0])
        self.description = str(self.description.component.value)
        self.stop()


class Homework(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.conn = self.bot.database_conn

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

    @app_commands.command(name="sethomework", description="Set a reminder for homework")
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
        except Exception:
            await interaction.response.send_message(embed=fail_embed)
            return

        current = datetime.now()
        remaining = current - dt
        if remaining <= timedelta(0):
            await interaction.response.send_message(embed=fail_embed)
            return

        store_dt = dt.strftime("%Y-%m-%d %H:%M:%S")
        await self.conn.execute(
            "INSERT INTO homework (?, ?, ?, ?)",
            [store_dt, hw.subject, hw.group, hw.description],
        )

        groupA = discord.utils.get(interaction.guild.roles, name="Group A")
        groupB = discord.utils.get(interaction.guild.roles, name="Group A")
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
        succ_embed.add_field(name="Subject", value=hw.subject)
        succ_embed.add_field(name="Description", value=hw.description)
        succ_embed.add_field(name="Deadline", value=print_dt)
        succ_embed.set_footer(text=f"You have ~{remaining.days} left.")

        group_roles = {"A": groupA, "B": groupB}
        ping = group_roles.get(hw.group)

        content = ping.mention if ping is not None else "@everyone"
        await hw_channel.send(embed=succ_embed, content=content)

        while True:
            tasks = await self.conn.execute(
                "SELECT * FROM homework ORDER BY date ASC LIMIT 1"
            ).fetchall()
            if len(tasks) == 0:
                break
            current = datetime.now()
            remaining_time = current - parser.parse(tasks[0][0])
            await asyncio.sleep(remaining_time.seconds)
            embed = discord.Embed(title="Deadline Reached", color=discord.Color.red())
            embed.add_field(name="Subject", value=tasks[0][1])
            embed.add_field(name="Description", value=tasks[0][3])
            embed.add_field(name="Was due at", value=tasks[0][0])
            embed.set_footer(text="Submission time is over! Hope everyone finshied it.")
            group_roles = {"A": groupA, "B": groupB}
            ping = group_roles.get(tasks[0][2])

            content = ping.mention if ping is not None else "@everyone"
            await hw_channel.send(embed=succ_embed, content=content)

        # await self.reminder_task.start()


async def setup(bot) -> None:
    await bot.add_cog(Homework(bot))
