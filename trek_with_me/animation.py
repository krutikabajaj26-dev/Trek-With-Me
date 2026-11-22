"""Hero and intro animations for Trek With Me."""

import tkinter as tk
from .config import COLORS
from .visuals import Image, ImageDraw, ImageEnhance, ImageOps, ImageTk


class AnimationMixin:
    def _draw_hero(self, _event=None):
        if not hasattr(self, "hero"):
            return
        width = max(1050, self.hero.winfo_width())
        height = max(600, self.hero.winfo_height())
        self.hero.delete("art")
        fort = self.selected_fort or (self.forts[0] if self.forts else {})
        photo = self._photo_for(fort)
        cache_key = (fort.get("id"), width, height)
        if photo is not None:
            if cache_key != self._hero_photo_key:
                fitted = ImageEnhance.Brightness(ImageOps.fit(photo, (width, height), method=Image.Resampling.LANCZOS)).enhance(0.66).convert("RGBA")
                shade = Image.new("RGBA", (width, height), (10, 17, 13, 66))
                draw = ImageDraw.Draw(shade)
                for x in range(width):
                    alpha = int(130 * (1 - x / width) + 42)
                    draw.line((x, 0, x, height), fill=(11, 17, 13, alpha))
                # A faint top sheen adds a polished, reflective feel without
                # washing out the fort photograph.
                sheen = Image.new("RGBA", (width, height), (0, 0, 0, 0))
                sheen_draw = ImageDraw.Draw(sheen)
                for y in range(min(height, 230)):
                    alpha = max(0, int(25 * (1 - y / 230)))
                    sheen_draw.line((0, y, width, y), fill=(255, 248, 228, alpha))
                sheen_draw.polygon(((width*.58, 0), (width*.79, 0), (width*.57, height*.34),
                                    (width*.47, height*.34)), fill=(255, 255, 255, 11))
                layered = Image.alpha_composite(Image.alpha_composite(fitted, shade), sheen)
                self.hero_image = ImageTk.PhotoImage(layered.convert("RGB"))
                self._hero_photo_key = cache_key
            self.hero.create_image(0, 0, image=self.hero_image, anchor="nw", tags="art")
        else:
            self.hero.create_rectangle(0, 0, width, height, fill="#344B3D", outline="", tags="art")
            for i, color in enumerate(("#65765D", "#526A50", "#405B45", "#2C4939")):
                y = height * (.42 + i * .12)
                self.hero.create_polygon(0, y+55, width*.18, y-70, width*.32, y+5, width*.52, y-90, width*.7, y+4, width*.86, y-55, width, y+8, width, height, 0, height, fill=color, outline="", tags="art")

        # Soft vignette and fine frame around the immersive photo.
        self.hero.create_rectangle(0, 0, width, height, fill="", outline="", tags="art")
        self.hero.create_text(width/2, 48, text="TREK WITH ME  ·  EXPLORE THE SAHYADRI FORTS", fill="#EEE8D8", font=("Segoe UI", 9, "bold"), tags="art")
        fort_name = fort.get("name", "Sahyadri Fort").replace(" Fort", "").upper()
        size = max(34, min(68, int(720 / max(1, len(fort_name)) * 1.5)))
        self.hero.create_text(width/2+2, height*.30+3, text=fort_name, fill="#111B15", font=("Segoe UI", size, "bold"), tags="art")
        self.hero.create_text(width/2, height*.30, text=fort_name, fill=COLORS["white"], font=("Segoe UI", size, "bold"), tags="art")
        self.hero.create_text(width/2, height*.30+55, text=fort.get("tagline", "A living landscape of history"), fill="#F4EBD9", font=("Georgia", 12, "italic"), tags="art")
        self.hero.create_text(width/2, height*.30+82, text=f"{fort.get('district', 'Maharashtra')}  ·  {fort.get('kind', 'fort').upper()} FORT", fill="#E2D6C0", font=("Segoe UI", 8, "bold"), tags="art")

        self.hero.create_oval(310, height*.30-26, 360, height*.30+24, outline="#F3EDE0", width=2, tags=("art", "previous"))
        self.hero.create_text(335, height*.30-1, text="‹", fill=COLORS["white"], font=("Georgia", 27), tags=("art", "previous"))
        self.hero.create_oval(width-360, height*.30-26, width-310, height*.30+24, outline="#F3EDE0", width=2, tags=("art", "next"))
        self.hero.create_text(width-335, height*.30-1, text="›", fill=COLORS["white"], font=("Georgia", 27), tags=("art", "next"))
        self.hero.tag_bind("previous", "<Button-1>", lambda _e: self._step_fort(-1))
        self.hero.tag_bind("next", "<Button-1>", lambda _e: self._step_fort(1))

        page_width = 32
        start = width/2 - (len(self.forts)-1)*page_width/2
        for index, item in enumerate(self.forts):
            tag = f"page-{index}"
            color = COLORS["lime"] if item.get("id") == fort.get("id") else "#F1EBDD"
            self.hero.create_text(start+index*page_width, height*.30+117, text=f"{index+1:02}", fill=color, font=("Segoe UI", 9, "bold"), tags=("art", tag))
            self.hero.tag_bind(tag, "<Button-1>", lambda _e, chosen=index: self._select_fort(self.forts[chosen]))

        self.hero.create_text(width/2, height-20, text=f"FIELD PHOTOGRAPH  ·  {fort.get('name', 'SAHYADRI').upper()}", fill="#EDE8DA", font=("Segoe UI", 8, "bold"), tags="art")
        self._position_panels(width, height)
    def _position_panels(self, width=None, height=None):
        if self._details_page is not None:
            return
        width = width or self.hero.winfo_width()
        height = height or self.hero.winfo_height()
        panel_height = max(390, height-130)
        self.hero.itemconfigure(self.left_window, width=282, height=panel_height)
        self.hero.itemconfigure(self.right_window, width=286, height=panel_height)
        offset = int(330 * (1-self._panel_progress/10))
        self.hero.coords(self.left_window, 20-offset, 18)
        self.hero.coords(self.right_window, width-306+offset, 18)
    def _show_intro(self):
        self._intro_start_id = None
        if not self.winfo_exists():
            return
        splash = tk.Toplevel(self)
        self._intro_window = splash
        splash.overrideredirect(True)
        splash.configure(bg="#17201B")
        splash.attributes("-topmost", True)
        splash.attributes("-alpha", 0.0)
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        splash.geometry(f"{sw}x{sh}+0+0")
        panel = tk.Frame(splash, bg="#17201B", highlightbackground="#D5B83E", highlightthickness=1)
        panel.pack(fill="both", expand=True)
        # A continuous, fast-moving photo strip introduces the forts before the dashboard.
        self._intro_canvas = tk.Canvas(panel, bg=COLORS["ink"], highlightthickness=0)
        self._intro_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self._intro_images = []
        self._intro_tiles = []
        tile_w, tile_h = max(250, min(360, sw//5)), sh
        self._intro_tile_width = tile_w
        for index, fort in enumerate(self.forts):
            photo = self._photo_for(fort)
            if photo is not None and ImageTk is not None:
                tile = ImageOps.fit(photo, (tile_w, tile_h), method=Image.Resampling.BILINEAR)
                tile = ImageEnhance.Brightness(tile).enhance(0.40)
                rendered = ImageTk.PhotoImage(tile)
            else:
                rendered = None
            self._intro_images.append(rendered)
            x = index * tile_w
            if rendered:
                item = self._intro_canvas.create_image(x, 0, image=rendered, anchor="nw")
            else:
                item = self._intro_canvas.create_rectangle(x, 0, x+tile_w, tile_h, fill="#344B3D", outline="")
            self._intro_tiles.append(item)
        self._intro_offset = 0
        # A restrained solid title plate keeps the lettering legible over the moving photos.
        plate_w = min(780, int(sw*.78))
        center_y = sh*.48
        self._intro_canvas.create_rectangle(sw/2-plate_w/2, center_y-142, sw/2+plate_w/2,
                                            center_y+142, fill="#17201B", outline="#D5B83E", width=2)
        self._intro_canvas.create_line(sw/2-plate_w*.36, center_y-99, sw/2+plate_w*.36,
                                       center_y-99, fill="#77867A", width=1)
        logo_size = max(38, min(58, int(sw/27)))
        self._intro_canvas.create_text(sw/2, center_y-45, text="▲  TREK WITH ME", fill=COLORS["white"],
                                       font=("Georgia", logo_size, "bold"))
        self._intro_canvas.create_text(sw/2, center_y+5, text="SAHYADRI FORT GUIDE", fill=COLORS["lime"],
                                       font=("Segoe UI", 12, "bold"))
        self._intro_canvas.create_text(sw/2, center_y+45, text="Stories carved into the Sahyadris",
                                       fill=COLORS["white"], font=("Georgia", 17, "italic"))
        self._intro_canvas.create_line(sw/2-plate_w*.36, center_y+82, sw/2+plate_w*.36,
                                       center_y+82, fill="#77867A", width=1)
        self._intro_canvas.create_text(sw/2, center_y+111, text="A LIVING ATLAS OF MAHARASHTRA'S FORTS",
                                       fill="#F1EBDD", font=("Segoe UI", 10, "bold"))
        self._fade_intro(0)
    def _scroll_intro_photos(self, distance=None):
        canvas = self._intro_canvas
        if canvas is None or not canvas.winfo_exists() or not self._intro_tiles:
            return
        tile_w = self._intro_tile_width
        if distance is None:
            distance = max(72, int(tile_w*len(self._intro_tiles)/24))
        total = tile_w * len(self._intro_tiles)
        self._intro_offset = (self._intro_offset + distance) % total
        for index, item in enumerate(self._intro_tiles):
            x = index * tile_w - self._intro_offset
            if x < -tile_w:
                x += total
            canvas.coords(item, x, 0)
    def _fade_intro(self, step):
        splash = self._intro_window
        if splash is None or not splash.winfo_exists():
            self._intro_canvas = None
            self._animate_side_widgets(0)
            return
        self._scroll_intro_photos()
        if step <= 3:
            splash.attributes("-alpha", step/3)
            splash.after(100, lambda: self._fade_intro(step+1))
        elif step <= 13:
            splash.after(100, lambda: self._fade_intro(step+1))
        elif step <= 19:
            splash.attributes("-alpha", max(0, (19-step)/6))
            splash.after(100, lambda: self._fade_intro(step+1))
        else:
            splash.destroy()
            self._intro_window = None
            self._intro_canvas = None
            self._intro_images = []
            self._intro_tiles = []
            self._animate_side_widgets(0)
    def _animate_side_widgets(self, step):
        self._panel_progress = min(10, step)
        self._position_panels()
        if step < 10 and self.winfo_exists():
            self.after(16, lambda: self._animate_side_widgets(step+1))
    def destroy(self):
        pending = getattr(self, "_intro_start_id", None)
        if pending:
            try:
                self.after_cancel(pending)
            except tk.TclError:
                pass
            self._intro_start_id = None
        splash = getattr(self, "_intro_window", None)
        if splash is not None:
            try:
                splash.destroy()
            except tk.TclError:
                pass
            self._intro_window = None
        self._intro_canvas = None
        self._intro_images = []
        self._intro_tiles = []
        if self._details_page is not None:
            try:
                self._details_page.destroy()
            except tk.TclError:
                pass
            self._details_page = None
        super().destroy()
