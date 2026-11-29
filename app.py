"""Local Sahyadri Fort Atlas desktop dashboard. Run with: python app.py"""

import tkinter as tk

from trek_with_me.animation import AnimationMixin
from trek_with_me.browsing import BrowsingMixin
from trek_with_me.config import COLORS
from trek_with_me.data import load_forts
from trek_with_me.details import DetailsMixin
from trek_with_me.layout import LayoutMixin
from trek_with_me.location import LocationMixin


class FortAtlasApp(LayoutMixin, AnimationMixin, BrowsingMixin, LocationMixin, DetailsMixin, tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Trek With Me")
        self.geometry("1420x900")
        self.minsize(360, 480)
        self.configure(bg=COLORS["ink"])
        self.forts = load_forts()
        self.filtered_forts = list(self.forts)
        self.featured_fort = next(
            (fort for fort in self.forts if fort.get("id") == "torna"),
            self.forts[0] if self.forts else None,
        )
        self.selected_fort = self.featured_fort
        self.photo_sources = {}
        self.photo_gallery_sources = {}
        self.satellite_sources = {}
        self.hero_image = None
        self._hero_photo_key = None
        self._home_photo_index = 0
        self._dashboard_photo_index = 0
        self._dashboard_satellite_mode = False
        self._intro_window = None
        self._intro_canvas = None
        self._intro_images = []
        self._intro_tiles = []
        self._intro_offset = 0
        self._intro_tile_width = 170
        self._collection_page = None
        self._guide_page = None
        self._guide_return_view = "discover"
        self._details_canvas = None
        self._details_scroll_tag = None
        self._distance_request_id = 0
        self.current_location = None
        self._configure_styles()
        self._layout()
        self._draw_hero()
        self._intro_start_id = self.after(100, self._show_intro)


if __name__ == "__main__":
    FortAtlasApp().mainloop()
