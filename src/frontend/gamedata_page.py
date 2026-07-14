from textual.app import App, ComposeResult
from textual.containers import Horizontal, VerticalScroll, ScrollableContainer
from textual.widget import Widget
from textual.widgets import Digits, Welcome, Button, Collapsible, Label, Header, Footer, ContentSwitcher, DataTable, Markdown
from textual import events

class GameData(Widget):
    def compose(self) -> ComposeResult:
        yield Label("Must install RidersPyTools to use this service!")
