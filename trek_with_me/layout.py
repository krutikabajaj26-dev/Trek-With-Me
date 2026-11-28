"""Shared dashboard layout and application branding."""

import tkinter as tk
from tkinter import ttk

from .config import COLORS, HOME_PHOTO_FILE, LOGO_FILE, PHOTO_DIR
from .visuals import Image, ImageOps, ImageTk


class LayoutMixin:
    def _photo_for(self, fort):
        if Image is None or not fort:
            return None
        fort_id = fort.get("id", "")
        if not fort_id:
            return None
        if fort_id not in self.photo_sources:
            try:
                with Image.open(PHOTO_DIR / f"{fort_id}.jpg") as image:
                    self.photo_sources[fort_id] = image.convert("RGB")
            except OSError:
                self.photo_sources[fort_id] = None
        return self.photo_sources[fort_id]

    def _home_photo(self):
        if Image is None:
            return None
        if not hasattr(self, "home_photo_source"):
            try:
                with Image.open(HOME_PHOTO_FILE) as image:
                    self.home_photo_source = image.convert("RGB")
            except OSError:
                self.home_photo_source = None
        return self.home_photo_source

    def _load_brand_photo(self, size):
        if Image is None or ImageTk is None or not LOGO_FILE.is_file():
            return None
        try:
            with Image.open(LOGO_FILE) as source:
                logo = source.convert("RGBA")
            bounds = logo.getchannel("A").getbbox()
            if bounds:
                logo = logo.crop(bounds)
            logo.thumbnail(size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(logo, master=self)
        except (OSError, ValueError):
            return None

    def _configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Glass.TCombobox", fieldbackground=COLORS["white"],
                        background=COLORS["white"], foreground=COLORS["text"],
                        arrowcolor=COLORS["forest"], padding=8)
        style.map("Glass.TCombobox", fieldbackground=[("readonly", COLORS["white"])],
                  foreground=[("readonly", COLORS["text"])])
        style.configure("Primary.TButton", background=COLORS["lime"], foreground=COLORS["ink"],
                        font=("Segoe UI", 9, "bold"), padding=(10, 8), borderwidth=0)
        style.map("Primary.TButton", background=[("active", "#E4C956")])
        style.configure("Glass.TButton", background=COLORS["panel_light"], foreground=COLORS["white"],
                        font=("Segoe UI", 9), padding=(10, 8), borderwidth=0)
        style.map("Glass.TButton", background=[("active", "#46544A")])

    def _layout(self):
        self.header = tk.Canvas(self, bg="#101D19", height=82, highlightthickness=0)
        self.header.place(x=0, y=0, relwidth=1, height=82)
        self.header.bind("<Configure>", self._draw_navigation)
        self.brand_logo_photo = self._load_brand_photo((42, 42))
        self.app_icon_photo = self._load_brand_photo((64, 64))
        if self.app_icon_photo is not None:
            self.iconphoto(True, self.app_icon_photo)

        # Discover is the default landing screen. Fort information is searched
        # from the separate collection view rather than fixed side panels.
        self.hero = tk.Canvas(self, bg=COLORS["ink"], highlightthickness=0)
        self.start_button = tk.Button(
            self.hero, text="START YOUR JOURNEY", command=self._focus_collection,
            bg=COLORS["lime"], fg=COLORS["ink"], activebackground="#E4C956",
            activeforeground=COLORS["ink"], relief="flat", padx=22, pady=10,
            font=("Segoe UI", 10, "bold"), cursor="hand2")
        self.history_button = tk.Button(
            self.hero, text="HISTORY & HIGHLIGHTS", command=self._open_guide,
            bg=COLORS["panel"], fg=COLORS["white"], activebackground="#354139",
            activeforeground=COLORS["white"], relief="flat", padx=22, pady=10,
            highlightbackground=COLORS["lime"], highlightthickness=1,
            font=("Segoe UI", 10, "bold"), cursor="hand2")
        self.hero.place(x=0, y=0, relwidth=1, relheight=1)
        self.hero.bind("<Configure>", self._draw_hero)
        self.current_view = "home"
        self._set_active_navigation("home")
        self.bind("<Configure>", self._adapt_layout, add="+")
        self.after_idle(self._adapt_layout)
        self.tk.call("raise", self.header._w)

    def _show_immersive_surface(self):
        if self.header.winfo_manager() == "pack":
            self.header.pack_forget()
        if self.hero.winfo_manager() == "pack":
            self.hero.pack_forget()
        self.hero.place(x=0, y=0, relwidth=1, relheight=1)
        self.header.place(x=0, y=0, relwidth=1)
        self.tk.call("raise", self.header._w)

    def _show_content_surface(self):
        if self.hero.winfo_manager() == "place":
            self.hero.place_forget()
        if self.header.winfo_manager() == "place":
            self.header.place_forget()
        if self.header.winfo_manager() != "pack":
            self.header.pack(fill="x")
        self.tk.call("raise", self.header._w)

    def _adapt_layout(self, event=None):
        if event is not None and event.widget is not self:
            return
        width = self.winfo_width()
        compact = width < 900
        header_height = 106 if compact else 82
        self.header.configure(height=header_height)
        if self.header.winfo_manager() == "place":
            self.header.place_configure(height=header_height)
        self.start_button.configure(
            font=("Segoe UI", 9 if compact else 10, "bold"),
            padx=16 if compact else 22, pady=8 if compact else 10)
        self.history_button.configure(
            font=("Segoe UI", 9 if compact else 10, "bold"),
            padx=16 if compact else 22, pady=8 if compact else 10)
        self._draw_navigation()

    def _set_active_navigation(self, current):
        self._navigation_current = current
        if hasattr(self, "header"):
            self._draw_navigation()

    def _draw_navigation(self, _event=None):
        if not hasattr(self, "header") or not self.header.winfo_exists():
            return
        canvas = self.header
        canvas.delete("all")
        width = max(360, canvas.winfo_width())
        compact = width < 900
        height = 106 if compact else 82
        canvas.configure(height=height)
        if canvas.winfo_manager() == "place":
            canvas.place_configure(height=height)

        navigation_view = getattr(self, "_navigation_current", "home")
        if navigation_view in {"home", "fort_dashboard"} and getattr(self, "_hero_backdrop_pil", None) is not None:
            source = self._hero_backdrop_pil
            header_image = ImageOps.fit(source, (width, height), method=Image.Resampling.LANCZOS,
                                        centering=(.5, .04)).convert("RGBA")
            tint = Image.new("RGBA", (width, height), (16, 29, 25, 152))
            header_image = Image.alpha_composite(header_image, tint)
            self._header_photo = ImageTk.PhotoImage(header_image.convert("RGB"), master=self)
            canvas.create_image(0, 0, image=self._header_photo, anchor="nw", tags="header_art")
        else:
            canvas.create_rectangle(0, 0, width, height, fill="#101D19", outline="")
        canvas.create_line(0, height-1, width, height-1, fill="#68736A")

        logo_size = 32 if compact else 42
        logo_x = 42 if compact else 52
        logo_y = 29 if compact else 39
        if self.brand_logo_photo is not None:
            canvas.create_image(logo_x, logo_y, image=self.brand_logo_photo)
        else:
            canvas.create_text(logo_x, logo_y, text="▲", fill=COLORS["lime"],
                               font=("Segoe UI", 22, "bold"))
        brand_x = logo_x + (logo_size // 2) + 10
        canvas.create_text(brand_x, 29 if compact else 28, text="TREK WITH ME",
                           anchor="w", fill=COLORS["white"],
                           font=("Segoe UI", 13 if compact else 15, "bold"))
        if not compact:
            canvas.create_text(brand_x, 51, text="SAHYADRI FORT GUIDE", anchor="w",
                               fill=COLORS["muted"], font=("Segoe UI", 7, "bold"))
        else:
            canvas.create_text(brand_x, 47, text="SAHYADRI FORT GUIDE", anchor="w",
                               fill=COLORS["muted"], font=("Segoe UI", 6, "bold"))

        active_home = getattr(self, "_navigation_current", "home") in {"home", "discover"}
        nav_font = ("Segoe UI", 8 if compact else 9, "bold")
        discover_color = COLORS["white"] if active_home else COLORS["muted"]
        collection_color = COLORS["muted"] if active_home else COLORS["white"]
        if compact:
            discover_pos = (30, 83)
            collection_pos = (112, 83)
            map_pos = (width-24, 83)
            distance_pos = (width-97, 83)
            discover_text, collection_text = "DISCOVER", "YOUR JOURNEY"
            map_text, distance_text = "MAP ↗", "DISTANCE"
        else:
            discover_pos = (306, 39)
            collection_pos = (422, 39)
            map_pos = (width-200, 39)
            distance_pos = (width-24, 39)
            discover_text, collection_text = "DISCOVER", "FORT COLLECTION"
            map_text, distance_text = "OPEN MAP ↗", "DISTANCE FROM ME"

        def nav_text(tag, position, text, color, command, anchor="w"):
            item = canvas.create_text(position[0], position[1], text=text, anchor=anchor,
                                      fill=color, font=nav_font, tags=("nav_link", tag))
            canvas.tag_bind(tag, "<Button-1>", lambda _event: command())
            canvas.tag_bind(tag, "<Enter>", lambda _event, i=item: canvas.itemconfigure(i, fill=COLORS["lime"]))
            canvas.tag_bind(tag, "<Leave>", lambda _event, i=item, c=color: canvas.itemconfigure(i, fill=c))

        nav_text("nav_discover", discover_pos, discover_text, discover_color, self._show_discover)
        nav_text("nav_collection", collection_pos, collection_text, collection_color, self._focus_collection)
        if navigation_view in {"home", "fort_dashboard"}:
            nav_text("nav_map", map_pos, map_text, COLORS["white"], self._open_selected_map, "e")
        distance_color = "#858C85" if getattr(self, "_distance_busy", False) else COLORS["lime"]
        distance_action = (lambda: None) if getattr(self, "_distance_busy", False) else self._open_distance_collection
        nav_text("nav_distance", distance_pos, distance_text, distance_color, distance_action, "e")
