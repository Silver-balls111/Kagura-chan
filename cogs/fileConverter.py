from pathlib import Path

import aiohttp
import discord
from discord import app_commands
from discord.ext import commands

from utils import converter


class Pdf(discord.ui.View):
    def __init__(self) -> None:
        super().__init__()
        self.value = None

    @discord.ui.button(label="To Pptx", style=discord.ButtonStyle.red)
    async def pptx(
        self, intearction: discord.Interaction, button: discord.ui.button
    ) -> None:
        self.value = "pptx"
        self.stop()

    @discord.ui.button(label="To Docx", style=discord.ButtonStyle.blurple)
    async def docx(
        self, intearction: discord.Interaction, button: discord.ui.button
    ) -> None:
        self.value = "docx"
        self.stop()

    async def pptxConverter(self, file: discord.Attachment) -> int:
        async with aiohttp.ClientSession() as session:
            async with session.get(file.url) as request:
                if request.status == 200:
                    with open(file.filename, "wb") as f:
                        async for chunk in request.content.iter_chunked(10000):
                            f.write(chunk)

                    converter.universal_converter(
                        file.filename, f"{file.filename[:-4]}.pptx"
                    )
                    return 0
                else:
                    return 1

    async def docxConverter(self, file: discord.Attachment) -> int:
        async with aiohttp.ClientSession() as session:
            async with session.get(file.url) as request:
                if request.status == 200:
                    with open(file.filename, "wb") as f:
                        async for chunk in request.content.iter_chunked(10000):
                            f.write(chunk)

                    converter.universal_converter(
                        file.filename, f"{file.filename[:-4]}.docx"
                    )
                    return 0
                else:
                    return 1


class Pptx(discord.ui.View):
    def __init__(self) -> None:
        super().__init__()
        self.value = None

    @discord.ui.button(label="To Pdf", style=discord.ButtonStyle.red)
    async def pptx(
        self, intearction: discord.Interaction, button: discord.ui.button
    ) -> None:
        self.value = "pdf"
        self.stop()

    @discord.ui.button(label="To Docx", style=discord.ButtonStyle.blurple)
    async def docx(
        self, intearction: discord.Interaction, button: discord.ui.button
    ) -> None:
        self.value = "docx"
        self.stop()

    async def pdfConverter(self, file: discord.Attachment) -> int:
        async with aiohttp.ClientSession() as session:
            async with session.get(file.url) as request:
                if request.status == 200:
                    with open(file.filename, "wb") as f:
                        async for chunk in request.content.iter_chunked(10000):
                            f.write(chunk)

                    converter.universal_converter(
                        file.filename, f"{file.filename[:-5]}.pdf"
                    )
                    return 0
                else:
                    return 1

    async def docxConverter(self, file: discord.Attachment) -> int:
        async with aiohttp.ClientSession() as session:
            async with session.get(file.url) as request:
                if request.status == 200:
                    with open(file.filename, "wb") as f:
                        async for chunk in request.content.iter_chunked(10000):
                            f.write(chunk)

                    converter.universal_converter(
                        file.filename, f"{file.filename[:-5]}.docx"
                    )
                    return 0
                else:
                    return 1


class Docx(discord.ui.View):
    def __init__(self) -> None:
        super().__init__()
        self.value = None

    @discord.ui.button(label="To Pdf", style=discord.ButtonStyle.green)
    async def pptx(
        self, intearction: discord.Interaction, button: discord.ui.button
    ) -> None:
        self.value = "pdf"
        self.stop()

    @discord.ui.button(label="To Pptx", style=discord.ButtonStyle.red)
    async def docx(
        self, intearction: discord.Interaction, button: discord.ui.button
    ) -> None:
        self.value = "pptx"
        self.stop()

    async def pdfConverter(self, file: discord.Attachment) -> int:
        async with aiohttp.ClientSession() as session:
            async with session.get(file.url) as request:
                if request.status == 200:
                    with open(file.filename, "wb") as f:
                        async for chunk in request.content.iter_chunked(10000):
                            f.write(chunk)

                    converter.universal_converter(
                        file.filename, f"{file.filename[:-5]}.pdf"
                    )
                    return 0
                else:
                    return 1

    async def pptxConverter(self, file: discord.Attachment) -> int:
        async with aiohttp.ClientSession() as session:
            async with session.get(file.url) as request:
                if request.status == 200:
                    with open(file.filename, "wb") as f:
                        async for chunk in request.content.iter_chunked(10000):
                            f.write(chunk)

                    converter.universal_converter(
                        file.filename, f"{file.filename[:-5]}.pptx"
                    )
                    return 0
                else:
                    return 1


class FileConverter(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name="fileconverter", description="convert different file types."
    )
    async def fileConverter(
        self, interaction: discord.Interaction, file: discord.Attachment
    ):
        support = [".pdf", ".docx", ".pptx"]
        print(file.filename)
        extension = (
            file.filenaame[-4:] if file.filename[-4:] in support else file.filename[-5:]
        )
        print(extension)
        if extension == ".pdf":
            pdf = Pdf()
            await interaction.response.send_message(view=pdf)
            await pdf.wait()
            if pdf.value == "pptx":
                ppt = await pdf.pptxConverter(file)
                if ppt == 0:
                    await interaction.edit_original_response(
                        attachments=[
                            discord.File(
                                f"{Path(__file__).parents[1]}/{file.filename[:-4]}.pptx"
                            )
                        ],
                        view=None,
                        content=None,
                    )
                    # delete the files after sending
                else:
                    embed = discord.Embed(
                        title="Error!",
                        description="Something went wrong with the conversion, please try again later",
                        color=0xE02B2B,
                    )
                    await interaction.edit_original_response(embed=embed, content=None)

            elif pdf.value == "docx":
                docx = await pdf.docxConverter(file)
                if docx == 0:
                    await interaction.edit_original_response(
                        attachments=[
                            discord.File(
                                f"{Path(__file__).parents[1]}/{file.filename[:-4]}.docx"
                            )
                        ],
                        view=None,
                        content=None,
                    )
                    # delete the files after sending

                else:
                    embed = discord.Embed(
                        title="Error!",
                        description="Something went wrong with the conversion, please try again later",
                        color=0xE02B2B,
                    )
                    await interaction.edit_original_response(embed=embed, content=None)

        elif extension == ".pptx":
            pptx = Pptx()
            await interaction.response.send_message(view=pptx)
            await pptx.wait()
            if pptx.value == "pdf":
                ppt = await pptx.pdfConverter(file)
                if ppt == 0:
                    await interaction.edit_original_response(
                        attachments=[
                            discord.File(
                                f"{Path(__file__).parents[1]}/{file.filename[:-5]}.pdf"
                            )
                        ],
                        view=None,
                        content=None,
                    )
                    # delete the files after sending
                else:
                    embed = discord.Embed(
                        title="Error!",
                        description="Something went wrong with the conversion, please try again later",
                        color=0xE02B2B,
                    )
                    await interaction.edit_original_response(embed=embed, content=None)

            elif pptx.value == "docx":
                docx = await pptx.docxConverter(file)
                if docx == 0:
                    await interaction.edit_original_response(
                        attachments=[
                            discord.File(
                                f"{Path(__file__).parents[1]}/{file.filename[:-5]}.docx"
                            )
                        ],
                        view=None,
                        content=None,
                    )
                    # delete the files after sending

                else:
                    embed = discord.Embed(
                        title="Error!",
                        description="Something went wrong with the conversion, please try again later",
                        color=0xE02B2B,
                    )
                    await interaction.edit_original_response(embed=embed, content=None)

        elif extension == ".docx":
            docx = Docx()
            await interaction.response.send_message(view=docx)
            await docx.wait()
            if docx.value == "pdf":
                ppt = await docx.pdfConverter(file)
                if ppt == 0:
                    await interaction.edit_original_response(
                        attachments=[
                            discord.File(
                                f"{Path(__file__).parents[1]}/{file.filename[:-5]}.pdf"
                            )
                        ],
                        view=None,
                        content=None,
                    )
                    # delete the files after sending
                else:
                    embed = discord.Embed(
                        title="Error!",
                        description="Something went wrong with the conversion, please try again later",
                        color=0xE02B2B,
                    )
                    await interaction.edit_original_response(embed=embed, content=None)

            elif docx.value == "pptx":
                docx = await docx.pptxConverter(file)
                if docx == 0:
                    await interaction.edit_original_response(
                        attachments=[
                            discord.File(
                                f"{Path(__file__).parents[1]}/{file.filename[:-5]}.pptx"
                            )
                        ],
                        view=None,
                        content=None,
                    )
                    # delete the files after sending

                else:
                    embed = discord.Embed(
                        title="Error!",
                        description="Something went wrong with the conversion, please try again later",
                        color=0xE02B2B,
                    )
                    await interaction.edit_original_response(embed=embed, content=None)

        else:
            await interaction.response.send_message("Unsupported file format.")


async def setup(bot) -> None:
    await bot.add_cog(FileConverter(bot))
