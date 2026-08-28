import discord
from discord import app_commands
from discord.ext import commands


class PingMember(commands.Cog):
    """
    Spam ping a member 5 times
    """

    def __init__(self, bot) -> None:
        self.bot = bot

    @app_commands.command(name="ping", description="Spam ping a member 5 times")
    async def pingMember(self, interaction: discord.Interaction, user: discord.User):
        member = discord.utils.get(interaction.guild.members, name=user.name)
        if member is None:
            await interaction.response.send_message(f"Couldn't find member {user.name}")
        elif await self.bot.is_owner(member):
            await interaction.response.send_message(f"Can't spam owner.")
        else:
            await interaction.response.send_message(member.mention * 5)


async def setup(bot) -> None:
    await bot.add_cog(PingMember(bot))
