from textual.app import ComposeResult
from textual.widget import Widget
from textual.widgets import Label, Checkbox

HOME_PAGE_MESSAGE = ("This updater is an online, GUI-based updater for Sonic Riders: Tournament Edition.\n"
                     "Before you start, read these requirements and guidelines provided:\n"
                     "\n"
                     "1. Ensure you have a copy of Sonic Riders (GameCube) that is:\n"
                     "  a. LEGALLY DUMPED BY YOURSELF (do NOT ask for a copy in our discord server)\n"
                     "  b. A USA (NTSC) copy (no EU/JP copy is compatible)\n"
                     "  c. Vanilla (unmodified, only the base game, no previous TE versions)\n"
                     "  d. For the GameCube (not to be confused with \"Sonic Riders: Zero Gravity\" for the Wii\n\n"
                     "2. An internet connection is REQUIRED for this patcher, as we download patcher files that convert your vanilla game\n"
                     "to a new, Sonic Riders: Tournament Edition ISO.\n\n"
                     "3. If you are stuck, having issues, or are unsure what to do, please join the Sonic Riders Competitive discord server at: https://discord.gg/sonicriders.\n"
                     " Visit the #tech-support channel there and make sure to post screenshots or videos of the issue to make it easier.\n\n"
                     "4. We will NEVER ask you to pay to play our mod. This project is a purely non-profit fan modification.\n\n"
                     "If you understand the terms and conditions above, please check the box below,\n"
                     "then click the \"Setup\" tab at the top of the screen to start.\n")

class HomePage(Widget):
    def compose(self) -> ComposeResult:
        yield Label(HOME_PAGE_MESSAGE)
        yield Checkbox("I have read and agreed to the terms and conditions.", id="i-agree-txt")
        # yield DataTable(id="home")

    def on_mount(self) -> None:
        pass
        # table = self.query_one(DataTable)
        # table.add_columns("Book", "Year")
        # table.add_rows(
        #     [
        #         (title.ljust(35), year)
        #         for title, year in (
        #         ("Dune", 1965),
        #         ("Dune Messiah", 1969),
        #         ("Children of Dune", 1976),
        #         ("God Emperor of Dune", 1981),
        #         ("Heretics of Dune", 1984),
        #         ("Chapterhouse: Dune", 1985),
        #     )
        #     ]
        # )