from textual.app import App, ComposeResult
from textual.containers import Horizontal, VerticalScroll, ScrollableContainer
from textual.widget import Widget
from textual.widgets import Digits, Welcome, Button, Collapsible, Label, Header, Footer, ContentSwitcher, DataTable, Markdown
from textual import events

class HomePage(Widget):
    def compose(self) -> ComposeResult:
        yield DataTable(id="home")

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("Book", "Year")
        table.add_rows(
            [
                (title.ljust(35), year)
                for title, year in (
                ("Dune", 1965),
                ("Dune Messiah", 1969),
                ("Children of Dune", 1976),
                ("God Emperor of Dune", 1981),
                ("Heretics of Dune", 1984),
                ("Chapterhouse: Dune", 1985),
            )
            ]
        )