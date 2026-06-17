import discord
from discord import app_commands, ui
from discord.ext import commands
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

    @app_commands.command(name="sethomework", description="Set a reminder for homework")
    async def setHomework(self, interaction: discord.Interaction) -> None:
        hw_form = HWForm()
        await interaction.response.send_modal(hw_form)
        await hw_form.wait()

        interaction = hw_form.interaction

        succ_embed = discord.Embed(
            title="Homework Reminder", color=discord.Color.yellow()
        )
        succ_embed.add_field(name="Subject", value=hw_form.subject)
        succ_embed.add_field(name="Description", value=hw_form.description)
        succ_embed.add_field(name="Deadline", value=hw_form.date)

        fail_embed = discord.Embed(
            title="Failed to set reminder",
            description="Invalid date time format.",
            color=discord.Color.red(),
        )
        fail_embed.set_author(
            name=interaction.user.name,
            icon_url=interaction.user.avatar,
        )
        await interaction.response.send_message(
            embed=fail_embed,
            content=f"{hw_form.subject}|{hw_form.date}|{hw_form.description}|{hw_form.group}",
        )


async def setup(bot) -> None:
    await bot.add_cog(Homework(bot))
