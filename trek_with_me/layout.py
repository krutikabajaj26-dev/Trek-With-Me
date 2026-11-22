"""Dashboard layout and panel behavior for Trek With Me."""

import ctypes
import os
import tkinter as tk
from tkinter import ttk
from .config import COLORS, PHOTO_DIR
from .visuals import Image, ImageDraw, ImageFilter, ImageOps, ImageTk


class LayoutMixin:
    def _configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Glass.TCombobox", fieldbackground=COLORS["panel_light"], background=COLORS["panel_light"], foreground=COLORS["white"], arrowcolor=COLORS["lime"], padding=6)
        style.map("Glass.TCombobox", fieldbackground=[("readonly", COLORS["panel_light"])], foreground=[("readonly", COLORS["white"])])
        style.configure("Primary.TButton", background=COLORS["lime"], foreground=COLORS["ink"], font=("Segoe UI", 9, "bold"), padding=(10, 8), borderwidth=0)
        style.map("Primary.TButton", background=[("active", "#E4C956")])
        style.configure("Glass.TButton", background=COLORS["panel_light"], foreground=COLORS["white"], font=("Segoe UI", 9), padding=(10, 8), borderwidth=0)
        style.map("Glass.TButton", background=[("active", "#46544A")])
    def _layout(self):
        header = tk.Frame(self, bg="#17201D", padx=23, pady=10,
                          highlightbackground="#68736A", highlightthickness=1)
        self.header = header
        header.pack(fill="x")
        tk.Label(header, text="▲", bg="#17201D", fg=COLORS["lime"], font=("Segoe UI", 20, "bold")).pack(side="left", padx=(0, 8))
        brand = tk.Frame(header, bg="#17201D")
        brand.pack(side="left")
        tk.Label(brand, text="TREK WITH ME", bg="#17201D", fg=COLORS["white"], font=("Segoe UI", 15, "bold")).pack(anchor="w")
        tk.Label(brand, text="SAHYADRI FORT GUIDE", bg="#17201D", fg=COLORS["muted"], font=("Segoe UI", 7, "bold")).pack(anchor="w")
        tk.Button(header, text="DISCOVER", command=self._focus_search, bg="#17201D", fg=COLORS["white"], activebackground="#27312B", activeforeground=COLORS["white"], relief="flat", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(42, 8))
        tk.Button(header, text="FORT COLLECTION", command=self._focus_collection, bg="#17201D", fg=COLORS["muted"], activebackground="#27312B", activeforeground=COLORS["white"], relief="flat", font=("Segoe UI", 9)).pack(side="left", padx=8)
        self.distance_nav = tk.Button(header, text="DISTANCE FROM ME", command=self._track_distance, bg="#17201D", fg=COLORS["lime"], activebackground="#27312B", activeforeground=COLORS["white"], relief="flat", font=("Segoe UI", 9, "bold"))
        self.distance_nav.pack(side="right", padx=8)
        tk.Button(header, text="OPEN MAP ↗", command=self._open_selected_map, bg="#17201D", fg=COLORS["white"], activebackground="#27312B", activeforeground=COLORS["white"], relief="flat", font=("Segoe UI", 9, "bold")).pack(side="right", padx=8)

        self.hero = tk.Canvas(self, bg=COLORS["ink"], highlightthickness=0)
        self.hero.pack(fill="both", expand=True)
        self.hero.bind("<Configure>", self._draw_hero)

        self.left_panel = self._make_panel()
        tk.Label(self.left_panel, text="THE FIELD GUIDE", bg=COLORS["panel"], fg=COLORS["lime"], font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=16, pady=(15, 2))
        tk.Label(self.left_panel, text="Explore the forts", bg=COLORS["panel"], fg=COLORS["white"], font=("Georgia", 17, "bold")).pack(anchor="w", padx=16, pady=(0, 9))
        self.search_hint = "Search forts or districts"
        self.search_var = tk.StringVar(value=self.search_hint)
        self.search_var.trace_add("write", self._filter)
        self.search_entry = tk.Entry(self.left_panel, textvariable=self.search_var, bg=COLORS["panel_light"], fg=COLORS["muted"], insertbackground=COLORS["white"], relief="flat", font=("Segoe UI", 10))
        self.search_entry.pack(fill="x", padx=14, pady=(0, 9), ipady=9)
        self.search_entry.bind("<FocusIn>", self._clear_search_hint)
        self.search_entry.bind("<FocusOut>", self._restore_search_hint)
        self.kind_var = tk.StringVar(value="All types")
        ttk.Combobox(self.left_panel, textvariable=self.kind_var, state="readonly", style="Glass.TCombobox", values=("All types", "Hill forts", "Sea forts")).pack(fill="x", padx=14, pady=(0, 7))
        self.district_var = tk.StringVar(value="All districts")
        districts = ("All districts", *sorted({f.get("district", "") for f in self.forts}))
        ttk.Combobox(self.left_panel, textvariable=self.district_var, state="readonly", style="Glass.TCombobox", values=districts).pack(fill="x", padx=14, pady=(0, 10))
        self.kind_var.trace_add("write", self._filter)
        self.district_var.trace_add("write", self._filter)
        tk.Frame(self.left_panel, bg=COLORS["line"], height=1).pack(fill="x", padx=14, pady=(0, 7))
        self.fort_list = tk.Listbox(self.left_panel, activestyle="none", exportselection=False, height=8, bg="#27332D", fg=COLORS["muted"], selectbackground=COLORS["lime"], selectforeground=COLORS["ink"], highlightthickness=0, relief="flat", font=("Segoe UI", 10), borderwidth=0)
        self.fort_list.pack(fill="x", padx=9, pady=(0, 10))
        self.fort_list.bind("<<ListboxSelect>>", self._select)
        self.result_count = tk.Label(self.left_panel, bg=COLORS["panel"], fg=COLORS["muted"], font=("Segoe UI", 8))
        self.result_count.pack(side="bottom", anchor="w", padx=15, pady=(0, 12))

        self.right_panel = self._make_panel()
        tk.Label(self.right_panel, text="FORT SNAPSHOT", bg=COLORS["panel"], fg=COLORS["lime"], font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=14, pady=(14, 8))
        self.photo_label = tk.Label(self.right_panel, bg=COLORS["panel_light"], bd=0)
        self.right_panel._glass_photo_label = self.photo_label
        self.photo_label.pack(fill="x", padx=12)
        self.summary_name = tk.Label(self.right_panel, bg=COLORS["panel"], fg=COLORS["white"], font=("Georgia", 19, "bold"), anchor="w")
        self.summary_name.pack(fill="x", padx=14, pady=(12, 0))
        self.summary_marathi = tk.Label(self.right_panel, bg=COLORS["panel"], fg=COLORS["lime"], font=("Nirmala UI", 11), anchor="w")
        self.summary_marathi.pack(fill="x", padx=14, pady=(1, 3))
        self.summary_tagline = tk.Label(self.right_panel, bg=COLORS["panel"], fg=COLORS["muted"], font=("Segoe UI", 9), wraplength=255, justify="left", anchor="w")
        self.summary_tagline.pack(fill="x", padx=14, pady=(0, 10))
        self.summary_facts = tk.Label(self.right_panel, bg=COLORS["panel_light"], fg=COLORS["white"], font=("Segoe UI", 9, "bold"), justify="left", anchor="w", padx=10, pady=9)
        self.summary_facts.pack(fill="x", padx=12, pady=(0, 9))
        self.summary_safety = tk.Label(self.right_panel, bg=COLORS["panel"], fg=COLORS["muted"], font=("Segoe UI", 8), wraplength=255, justify="left", anchor="w")
        self.summary_safety.pack(fill="x", padx=14, pady=(0, 10))
        self.distance_status = tk.Label(self.right_panel, bg=COLORS["panel"], fg="#E6D7B7", font=("Segoe UI", 8, "bold"), wraplength=255, justify="left", anchor="w")
        self.distance_status.pack(fill="x", padx=14, pady=(0, 8))
        self.distance_status.configure(text="Approximate straight-line distance · uses internet location")
        self.track_distance_button = ttk.Button(self.right_panel, text="Distance from my location", style="Glass.TButton", command=self._track_distance)
        self.track_distance_button.pack(fill="x", padx=12, pady=(0, 6))
        self.manual_location_button = ttk.Button(self.right_panel, text="Enter coordinates manually", style="Glass.TButton", command=self._open_manual_location)
        self.manual_location_button.pack(fill="x", padx=12, pady=(0, 6))
        self.manual_location_button.pack_forget()
        self.history_button = ttk.Button(self.right_panel, text="History & highlights", style="Glass.TButton", command=self._open_details)
        self.history_button.pack(fill="x", padx=12, pady=(0, 6))
        self.map_button = ttk.Button(self.right_panel, text="Open location in Maps  ↗", style="Primary.TButton", command=self._open_selected_map)
        self.map_button.pack(fill="x", padx=12, pady=(0, 13))

        self.left_window = self.hero.create_window(-330, 82, window=self.left_panel, anchor="nw", width=282, height=620)
        self.right_window = self.hero.create_window(1500, 82, window=self.right_panel, anchor="nw", width=286, height=620)
    def _make_panel(self):
        panel = tk.Frame(self, bg=COLORS["panel"], highlightbackground="#7C897D", highlightthickness=1, bd=0)
        glass_background = tk.Label(panel, bg=COLORS["panel"], bd=0, highlightthickness=0)
        glass_background.place(x=1, y=1, relwidth=1, relheight=1, width=-2, height=-2)
        panel._glass_background = glass_background
        panel.bind("<Configure>", lambda event, target=panel: self._draw_glass_panel(target, event.width, event.height))
        self._draw_glass_panel(panel, 282, 620)
        return panel
    def _draw_glass_panel(self, panel, width, height):
        background = getattr(panel, "_glass_background", None)
        if background is None or width < 5 or height < 5:
            return
        size = (width, height)
        cache_key = (size, (self.selected_fort or {}).get("id"))
        if getattr(panel, "_glass_size", None) == cache_key:
            return
        panel._glass_size = cache_key
        if os.name == "nt":
            # The Windows layered child window blends this panel over the hero
            # photograph directly; avoid stacking a second photo texture on it.
            background.configure(image="", bg=COLORS["panel"])
            panel._glass_pil = None
            panel._glass_image = None
            return
        fort_image = self._photo_for(self.selected_fort)
        if Image is None or fort_image is None:
            background.configure(image="", bg=COLORS["panel"])
            panel._glass_image = None
            return
        width, height = max(1, width-2), max(1, height-2)
        scene = ImageOps.fit(fort_image, (width, height), method=Image.Resampling.BILINEAR)
        scene = scene.filter(ImageFilter.GaussianBlur(radius=7))
        tint = Image.new("RGB", (width, height), (27, 39, 32))
        glass = Image.blend(scene, tint, 0.60).convert("RGBA")
        reflection = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(reflection)
        draw.polygon(((width*.55, 0), (width*.84, 0), (width*.57, height*.43),
                      (width*.43, height*.43)), fill=(226, 234, 221, 24))
        for y in range(min(90, height)):
            alpha = max(0, int(22*(1-y/90)))
            draw.line((0, y, width, y), fill=(255, 255, 255, alpha))
        panel._glass_pil = Image.alpha_composite(glass, reflection).convert("RGB")
        panel._glass_image = ImageTk.PhotoImage(panel._glass_pil)
        background.configure(image=panel._glass_image, bg=COLORS["panel"])
        panel.after_idle(lambda target=panel: self._blend_text_backgrounds(target))
    def _apply_panel_transparency(self):
        if os.name != "nt":
            return
        user32 = ctypes.windll.user32
        get_style = user32.GetWindowLongW
        set_style = user32.SetWindowLongW
        set_layered = user32.SetLayeredWindowAttributes
        get_style.argtypes = [ctypes.c_void_p, ctypes.c_int]
        get_style.restype = ctypes.c_long
        set_style.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_long]
        set_style.restype = ctypes.c_long
        set_layered.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_ubyte, ctypes.c_uint]
        set_layered.restype = ctypes.c_int
        ex_style_index = -20
        layered_style = 0x00080000
        alpha_flag = 0x00000002
        color_key_flag = 0x00000001
        clear_key = 0x00030201  # RGB(1, 2, 3), used only behind text labels.

        def enable_layered(widget, key=None, alpha=255, flags=alpha_flag):
            hwnd = widget.winfo_id()
            style = get_style(hwnd, ex_style_index)
            set_style(hwnd, ex_style_index, style | layered_style)
            if key is not None:
                widget.configure(bg="#010203", bd=0, relief="flat", highlightthickness=0)
                set_layered(hwnd, clear_key, 255, color_key_flag)
            else:
                set_layered(hwnd, 0, alpha, flags)

        for panel in (self.left_panel, self.right_panel):
            enable_layered(panel, alpha=242)
            enable_layered(panel._glass_background, alpha=168)
            for widget in panel.winfo_children():
                if widget is getattr(panel, "_glass_background", None):
                    continue
                if isinstance(widget, tk.Label) and widget is not getattr(panel, "_glass_photo_label", None):
                    enable_layered(widget, key=clear_key)
                elif isinstance(widget, (tk.Listbox, tk.Entry, ttk.Combobox)):
                    enable_layered(widget, alpha=232)
    def _blend_text_backgrounds(panel):
        backdrop = getattr(panel, "_glass_pil", None)
        if backdrop is None or ImageTk is None:
            return
        for widget in panel.winfo_children():
            if not isinstance(widget, tk.Label) or widget is getattr(panel, "_glass_background", None):
                continue
            if widget is getattr(panel, "_glass_photo_label", None):
                continue
            width, height = widget.winfo_width(), widget.winfo_height()
            if width < 3 or height < 3:
                continue
            left, top = max(0, widget.winfo_x()-1), max(0, widget.winfo_y()-1)
            patch = backdrop.crop((left, top, min(backdrop.width, left+width), min(backdrop.height, top+height)))
            if patch.width < 2 or patch.height < 2:
                continue
            cache_key = (getattr(panel, "_glass_size", None), widget.winfo_x(), widget.winfo_y(), width, height)
            if getattr(widget, "_glass_label_key", None) == cache_key:
                continue
            widget._glass_label_key = cache_key
            widget._glass_text_image = ImageTk.PhotoImage(patch)
            widget.configure(image=widget._glass_text_image, compound="center", bg=COLORS["panel"],
                              bd=0, relief="flat", highlightthickness=0)
    def _photo_for(self, fort):
        if Image is None or not fort:
            return None
        fort_id = fort.get("id", "")
        if fort_id not in self.photo_sources:
            path = PHOTO_DIR / f"{fort_id}.jpg"
            try:
                with Image.open(path) as image:
                    self.photo_sources[fort_id] = image.convert("RGB")
            except OSError:
                self.photo_sources[fort_id] = None
        return self.photo_sources[fort_id]
