"""Local Sahyadri Fort Atlas desktop dashboard. Run with: python app.py"""

import tkinter as tk

from fort_atlas.animation import AnimationMixin
from fort_atlas.browsing import BrowsingMixin
from fort_atlas.config import COLORS
from fort_atlas.data import load_forts
from fort_atlas.details import DetailsMixin
from fort_atlas.layout import LayoutMixin
from fort_atlas.location import LocationMixin


class FortAtlasApp(LayoutMixin, AnimationMixin, BrowsingMixin, LocationMixin, DetailsMixin, tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sahyadri Fort Atlas")
        self.geometry("1420x900")
        self.minsize(1050, 720)
        self.configure(bg=COLORS["ink"])
        self.forts = load_forts()
        self.filtered_forts = list(self.forts)
        self.selected_fort = self.forts[0] if self.forts else None
        self.photo_sources = {}
        self.hero_image = None
        self.side_photo = None
        self._hero_photo_key = None
        self._panel_progress = 0
        self._intro_window = None
        self._intro_canvas = None
        self._intro_images = []
        self._intro_tiles = []
        self._intro_offset = 0
        self._intro_tile_width = 170
        self._details_page = None
        self._details_canvas = None
        self._details_scroll_tag = None
        self._distance_request_id = 0
        self.current_location = None
        self._configure_styles()
        self._layout()
        self._populate_list()
        self._show_fort(self.selected_fort)
        self._draw_hero()
        self.after_idle(self._apply_panel_transparency)
        self._intro_start_id = self.after(100, self._show_intro)


if __name__ == "__main__":
    FortAtlasApp().mainloop()
