from pathlib import Path

import aiohttp
import discord
from discord import app_commands
from discord.ext import commands

from utils import converter


class ConverterView(discord.ui.View):
    def __init__(self, *, exclude: set[str] | None = None) -> None:
        super().__init__()
        self.value: str | None = None

        # remove any buttons the subclass doesn't want
        for name in (exclude or set()):
            item = getattr(self, name, None)
            if item is not None:
                self.remove_item(item)

    @discord.ui.button(label="To Pptx", style=discord.ButtonStyle.red)
    async def to_pptx(
        self, intearction: discord.Interaction, button: discord.ui.button
    ) -> None:
        self.value = "pptx"
        self.stop()

    @discord.ui.button(label="To Docx", style=discord.ButtonStyle.blurple)
    async def to_docx(
        self, intearction: discord.Interaction, button: discord.ui.button
    ) -> None:
        self.value = "docx"
        self.stop()

    @discord.ui.button(label="To Pdf", style=discord.ButtonStyle.red)
    async def to_pdf(
        self, intearction: discord.Interaction, button: discord.ui.button
    ) -> None:
        self.value = "pdf"
        self.stop()

class Converter:
    def __init__(self, file_path: Path):
        self.file_path: Path = file_path

    async def pptxConverter(self, file_url: str) -> bool:
        async with aiohttp.ClientSession() as session, session.get(file_url) as request:
                if request.status == 200:
                    with open(self.file_path, 'wb') as f:
                        async for chunk in request.content.iter_chunked(10000):
                            f.write(chunk)

                    converter.universal_converter(
                        self.file_path, self.file_path.with_suffix('.pptx')
                    )
                    return True
                else:
                    return False

    async def docxConverter(self, file_url: str) -> bool:
        async with aiohttp.ClientSession() as session, session.get(file_url) as request:
                if request.status == 200:
                    with open(self.file_path, 'wb') as f:
                        async for chunk in request.content.iter_chunked(10000):
                            f.write(chunk)

                    converter.universal_converter(
                        self.file_path, self.file_path.with_suffix('.docx')
                    )
                    return True
                else:
                    return False

    async def pdfConverter(self, file_url: str) -> bool:
        async with aiohttp.ClientSession() as session, session.get(file_url) as request:
                if request.status == 200:
                    with open(self.file_path, 'wb') as f:
                        async for chunk in request.content.iter_chunked(10000):
                            f.write(chunk)

                    converter.universal_converter(
                        self.file_path, self.file_path.with_suffix('.pdf')
                    )
                    return True
                else:
                    return False

class Pdf(ConverterView, Converter):
    def __init__(self, file_path: Path) -> None:
        ConverterView.__init__(self, exclude={"to_pdf"})
        Converter.__init__(self, file_path)


class Pptx(ConverterView, Converter):
    def __init__(self, file_path: Path) -> None:
        ConverterView.__init__(self, exclude={"to_pptx"})
        Converter.__init__(self, file_path)

class Docx(ConverterView, Converter):
    def __init__(self, file_path: Path) -> None:
        ConverterView.__init__(self, exclude={"to_docx"})
        Converter.__init__(self, file_path)


def dirCleanUp(dir: Path):
    for file in dir.iterdir():
        file.unlink(missing_ok=True)


class FileConverter(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.fail_embed: discord.Embed = discord.Embed(
                    title="Error!",
                    description="Something went wrong with the conversion, please try again later",
                    color=0xE02B2B,
                )
        self.temp_dir: Path = Path(__file__).parents[1] / "temp"
        self.file_path: Path|None = None

    @app_commands.command(name="fileconverter", description="convert different file types.")
    async def fileConverter(self, interaction: discord.Interaction, file: discord.Attachment):
        """
        Converts file formats, currently supported: pdf, pptx, docx
        """
        self.file_path = self.temp_dir / f"{file.filename}"
        extension = Path(file.filename).suffix

        if extension == ".pdf":
            pdf = Pdf(self.file_path)
            await interaction.response.send_message(view=pdf)
            await pdf.wait()

            if pdf.value == "pptx":
                ppt = await pdf.pptxConverter(file.url)
                if ppt:
                    await interaction.edit_original_response(
                        attachments=[
                            discord.File(
                                self.file_path.with_suffix('.pptx')
                            )
                        ],
                        view=None,
                        content=None,
                    )
                else:
                    await interaction.edit_original_response(embed=self.fail_embed, content=None)
                dirCleanUp(self.temp_dir)

            elif pdf.value == "docx":
                docx = await pdf.docxConverter(file.url)
                if docx:
                    await interaction.edit_original_response(
                        attachments=[
                            discord.File(
                                self.file_path.with_suffix('.docx')
                            )
                        ],
                        view=None,
                        content=None,
                    )
                else:
                    await interaction.edit_original_response(embed=self.fail_embed, content=None)
                dirCleanUp(self.temp_dir)

        elif extension == ".pptx":
            pptx = Pptx(self.file_path)
            await interaction.response.send_message(view=pptx)
            await pptx.wait()

            if pptx.value == "pdf":
                ppt = await pptx.pdfConverter(file.url)
                if ppt:
                    await interaction.edit_original_response(
                        attachments=[
                            discord.File(
                                self.file_path.with_suffix('.pdf')
                            )
                        ],
                        view=None,
                        content=None,
                    )
                else:
                    await interaction.edit_original_response(embed=self.fail_embed, content=None)
                dirCleanUp(self.temp_dir)

            elif pptx.value == "docx":
                docx = await pptx.docxConverter(file.url)
                if docx:
                    await interaction.edit_original_response(
                        attachments=[
                            discord.File(
                                self.file_path.with_suffix('.docx')
                            )
                        ],
                        view=None,
                        content=None,
                    )
                else:
                    await interaction.edit_original_response(embed=self.fail_embed, content=None)
                dirCleanUp(self.temp_dir)

        elif extension == ".docx":
            docx = Docx(self.file_path)
            await interaction.response.send_message(view=docx)
            await docx.wait()

            if docx.value == "pdf":
                ppt = await docx.pdfConverter(file.url)
                if ppt:
                    await interaction.edit_original_response(
                        attachments=[
                            discord.File(
                                self.file_path.with_suffix('.pdf')
                            )
                        ],
                        view=None,
                        content=None,
                    )
                else:
                    await interaction.edit_original_response(embed=self.fail_embed, content=None)
                dirCleanUp(self.temp_dir)

            elif docx.value == "pptx":
                docx = await docx.pptxConverter(file.url)
                if docx:
                    await interaction.edit_original_response(
                        attachments=[
                            discord.File(
                                self.file_path.with_suffix('.pptx')
                            )
                        ],
                        view=None,
                        content=None,
                    )
                else:
                    await interaction.edit_original_response(embed=self.fail_embed, content=None)
                dirCleanUp(self.temp_dir)

        else:
            await interaction.response.send_message("Unsupported file format.")


async def setup(bot) -> None:
    await bot.add_cog(FileConverter(bot))
