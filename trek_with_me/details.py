"""History and highlights views for Trek With Me."""

import tkinter as tk
from tkinter import ttk
from .config import COLORS
from .visuals import Image, ImageOps, ImageTk


class DetailsMixin:
    def _open_details(self):
        fort = self.selected_fort
        if not fort:
            return
        self._remove_details_scroll_bindings()
        if self._details_page is not None:
            self._details_page.destroy()
        self.header.pack_forget()
        self.hero.pack_forget()
        page = tk.Frame(self, bg=COLORS["cream"])
        self._details_page = page
        page.pack(fill="both", expand=True)
        page_header = tk.Frame(page, bg=COLORS["forest"], padx=26, pady=14)
        page_header.pack(fill="x")
        tk.Button(page_header, text="‹  Back to atlas", command=self._close_details,
                  bg=COLORS["forest"], fg=COLORS["white"], activebackground="#456D55",
                  activeforeground=COLORS["white"], relief="flat", font=("Segoe UI", 10, "bold"),
                  cursor="hand2").pack(side="left")
        tk.Label(page_header, text="FORT FIELD GUIDE", bg=COLORS["forest"], fg="#E7D6B5",
                 font=("Segoe UI", 9, "bold")).pack(side="right")
        wrapper = tk.Frame(page, bg=COLORS["cream"])
        wrapper.pack(fill="both", expand=True)
        detail_canvas = tk.Canvas(wrapper, bg=COLORS["cream"], highlightthickness=0)
        self._details_canvas = detail_canvas
        scrollbar = ttk.Scrollbar(wrapper, orient="vertical", command=detail_canvas.yview)
        detail_canvas.configure(yscrollcommand=scrollbar.set)
        detail_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        details = tk.Frame(detail_canvas, bg=COLORS["cream"], padx=30, pady=24)
        window_id = detail_canvas.create_window((0, 0), window=details, anchor="nw")
        details.bind("<Configure>", lambda _e: detail_canvas.configure(scrollregion=detail_canvas.bbox("all")))
        def fit_detail_content(event):
            detail_canvas.itemconfigure(window_id, width=event.width)
            if photo is not None:
                image_width = max(520, min(1600, event.width-60))
                if image_width != getattr(self, "_details_photo_width", None):
                    image_height = int(image_width * .32)
                    banner = ImageOps.fit(photo, (image_width, image_height), method=Image.Resampling.LANCZOS)
                    self._details_photo = ImageTk.PhotoImage(banner)
                    self._details_photo_width = image_width
                    banner_label.configure(image=self._details_photo)
        detail_canvas.bind("<Configure>", fit_detail_content)

        tk.Label(details, text=fort.get("name", "Fort"), bg=COLORS["cream"], fg=COLORS["terracotta"], font=("Georgia", 26, "bold")).pack(anchor="w")
        tk.Label(details, text=fort.get("marathi_name", ""), bg=COLORS["cream"], fg=COLORS["forest"], font=("Nirmala UI", 14)).pack(anchor="w", pady=(2, 4))
        tk.Label(details, text=fort.get("tagline", ""), bg=COLORS["cream"], fg="#746457", font=("Georgia", 11, "italic"), wraplength=650).pack(anchor="w", pady=(0, 16))
        photo = self._photo_for(fort)
        if photo is not None:
            self._details_photo_width = None
            banner_label = tk.Label(details, bg=COLORS["sand"], bd=0)
            banner_label.pack(fill="x", pady=(0, 16))
        facts = tk.Label(details, text=f"{fort.get('district', '—')} district   ·   {fort.get('kind', 'fort').title()} fort   ·   {fort.get('elevation_m', '—')} m   ·   Visit: {fort.get('allow_time', '—')}", bg=COLORS["sand"], fg=COLORS["text"], font=("Segoe UI", 10, "bold"), padx=13, pady=12, wraplength=650, justify="left")
        facts.pack(fill="x")

        def section(title, content):
            tk.Label(details, text=title, bg=COLORS["cream"], fg=COLORS["terracotta"], font=("Georgia", 16, "bold")).pack(anchor="w", pady=(18, 5))
            tk.Label(details, text=content, bg=COLORS["cream"], fg=COLORS["text"], font=("Segoe UI", 10), wraplength=650, justify="left", anchor="w").pack(anchor="w", fill="x")

        section("History", fort.get("significance", "History information is not available yet."))
        if fort.get("moments"):
            section("Moments in history", "\n\n".join(f"{x.get('year', '')}  ·  {x.get('title', '')}\n{x.get('text', '')}" for x in fort["moments"]))
        if fort.get("highlights"):
            section("Places to explore", "\n\n".join(f"{x.get('label', '')}\n{x.get('text', '')}" for x in fort["highlights"]))
        section("Getting there", fort.get("getting_up", "Route information is not available yet."))
        section("Before you go", f"Suggested time: {fort.get('allow_time', '—')}\n\nSafety: {fort.get('safety', 'Follow local guidance and take care on the trail.')}")
        tk.Button(details, text="Open location in Google Maps ↗", command=self._open_selected_map, bg=COLORS["forest"], fg=COLORS["white"], relief="flat", padx=14, pady=9).pack(anchor="w", pady=20)
        self._enable_details_trackpad_scroll(wrapper)
        self.bind("<Escape>", lambda _event: self._close_details())
    def _enable_details_trackpad_scroll(self, container):
        tag = f"FortDetailsScroll{id(self)}"
        self._details_scroll_tag = tag
        self.bind_class(tag, "<MouseWheel>", self._scroll_details)
        self.bind_class(tag, "<Button-4>", self._scroll_details)
        self.bind_class(tag, "<Button-5>", self._scroll_details)

        def add_tag(widget):
            widget.bindtags((tag, *widget.bindtags()))
            for child in widget.winfo_children():
                add_tag(child)

        add_tag(container)
    def _scroll_details(self, event):
        canvas = self._details_canvas
        if canvas is None or self._details_page is None:
            return
        if getattr(event, "num", None) == 4:
            direction, steps = -1, 1
        elif getattr(event, "num", None) == 5:
            direction, steps = 1, 1
        else:
            delta = getattr(event, "delta", 0)
            direction = -1 if delta > 0 else 1
            steps = max(1, int(abs(delta)/120))
        canvas.yview_scroll(direction*steps, "units")
        return "break"
    def _remove_details_scroll_bindings(self):
        tag = self._details_scroll_tag
        if tag:
            for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                self.unbind_class(tag, sequence)
            self._details_scroll_tag = None
    def _close_details(self):
        self._remove_details_scroll_bindings()
        if self._details_page is not None:
            self._details_page.destroy()
            self._details_page = None
        self._details_canvas = None
        self.header.pack(fill="x")
        self.hero.pack(fill="both", expand=True)
        self._draw_hero()
