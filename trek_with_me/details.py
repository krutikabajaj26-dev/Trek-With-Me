"""Fort category selectors and the scrollable history guide."""

import tkinter as tk
from tkinter import ttk

from .config import COLORS
from .visuals import Image, ImageOps, ImageTk


class DetailsMixin:
    def _open_collection(self):
        if self._collection_page is None:
            self._build_collection_page()
        if self._guide_page is not None:
            self._guide_page.pack_forget()
        self._show_content_surface()
        self._collection_page.pack(fill="both", expand=True)
        self.current_view = "collection"
        self._set_active_navigation("collection")

    def _build_collection_page(self):
        page = tk.Frame(self, bg=COLORS["cream"])
        self._collection_page = page

        heading = tk.Frame(page, bg=COLORS["cream"], padx=36)
        heading.pack(fill="x", pady=(28, 10))
        tk.Label(heading, text="YOUR JOURNEY", bg=COLORS["cream"],
                 fg=COLORS["terracotta"], font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self._collection_title = tk.Label(heading, text="Choose your next fort", bg=COLORS["cream"],
                                          fg=COLORS["text"], font=("Georgia", 24, "bold"))
        self._collection_title.pack(anchor="w", pady=(3, 0))
        tk.Label(heading, text="Select a fort from the list, then open its dashboard.",
                 bg=COLORS["cream"], fg="#746457", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 0))

        selector = tk.Frame(page, bg=COLORS["white"], padx=28, pady=24,
                            highlightbackground="#D8CCB5", highlightthickness=1)
        selector.pack(fill="x", padx=36, pady=(12, 8))

        hills = [fort for fort in self.forts if fort.get("kind", "").casefold() == "hill"]
        seas = [fort for fort in self.forts if fort.get("kind", "").casefold() == "sea"]
        grouped_forts = [(fort, "Hill fort") for fort in hills] + [(fort, "Sea fort") for fort in seas]
        self._fort_options = {
            f"{fort.get('name', 'Fort')}   ·   {category}": fort
            for fort, category in grouped_forts
        }
        self.fort_choice_placeholder = "Choose your next fort"
        tk.Label(selector, text=f"ALL FORTS  ·  {len(self.forts)}  ·  {len(hills)} hill  ·  {len(seas)} sea",
                 bg=COLORS["white"], fg=COLORS["forest"],
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 6))
        self.fort_choice_var = tk.StringVar(value=self.fort_choice_placeholder)
        self.fort_choice_dropdown = ttk.Combobox(
            selector, textvariable=self.fort_choice_var, state="readonly",
            style="Glass.TCombobox",
            values=(self.fort_choice_placeholder, *self._fort_options.keys()))
        self.fort_choice_dropdown.pack(fill="x", ipady=6)
        self.fort_choice_dropdown.bind("<<ComboboxSelected>>", self._update_fort_choice)
        self.view_fort_button = ttk.Button(
            selector, text="View fort", style="Primary.TButton",
            command=self._open_selected_fort_dashboard, state="disabled")
        self.view_fort_button.pack(anchor="w", pady=(14, 0))

        self.collection_hint = tk.Label(
            page, text="The selected fort opens with its photograph and a History & Highlights button.",
            bg=COLORS["cream"], fg="#746457", font=("Georgia", 13, "italic"))
        self.collection_hint.pack(anchor="w", padx=38, pady=(8, 14))

        actions = tk.Frame(page, bg=COLORS["cream"], padx=36)
        actions.pack(fill="x", side="bottom", pady=(8, 20))
        self.distance_status = tk.Label(
            actions, text="Approximate straight-line distance · uses internet location",
            bg=COLORS["cream"], fg=COLORS["forest"], font=("Segoe UI", 9), anchor="w")
        self.distance_status.pack(side="left", fill="x", expand=True)
        self.track_distance_button = ttk.Button(
            actions, text="Distance from me", style="Glass.TButton", command=self._track_distance)
        self.track_distance_button.pack(side="right", padx=(8, 0))
        self.manual_location_button = ttk.Button(
            actions, text="Enter coordinates", style="Glass.TButton", command=self._open_manual_location)
        self.manual_location_button.pack(side="right", padx=(8, 0))
        self._collection_heading = heading
        self._collection_selector = selector
        self._collection_actions = actions
        page.bind("<Configure>", self._adapt_collection_page)

    def _adapt_collection_page(self, event):
        if event.widget is not self._collection_page:
            return
        width = event.width
        padding = max(14, min(36, int(width * .04)))
        self._collection_heading.configure(padx=padding)
        self._collection_selector.configure(padx=max(16, int(padding * .8)),
                                            pady=16 if width < 700 else 24)
        self._collection_selector.pack_configure(padx=padding)
        self.collection_hint.pack_configure(padx=padding + 2)
        self._collection_actions.configure(padx=padding)
        if width < 650:
            self.distance_status.pack_forget()
            self.manual_location_button.pack_forget()
            self.track_distance_button.pack_forget()
            self.distance_status.pack(side="top", fill="x", pady=(0, 8))
            self.manual_location_button.pack(side="left", padx=(0, 8))
            self.track_distance_button.pack(side="left")
            self.distance_status.configure(wraplength=max(220, width - padding * 2))
        else:
            self.distance_status.pack_forget()
            self.manual_location_button.pack_forget()
            self.track_distance_button.pack_forget()
            self.distance_status.pack(side="left", fill="x", expand=True)
            self.track_distance_button.pack(side="right", padx=(8, 0))
            self.manual_location_button.pack(side="right", padx=(8, 0))
            self.distance_status.configure(wraplength=max(120, width - 290))
        self._collection_title.configure(font=("Georgia", 20 if width < 700 else 24, "bold"))

    def _update_fort_choice(self, _event=None):
        chosen = self.fort_choice_var.get() in self._fort_options
        self.view_fort_button.configure(state="normal" if chosen else "disabled")

    def _open_selected_fort_dashboard(self):
        fort = self._fort_options.get(self.fort_choice_var.get())
        if fort:
            self._show_fort_dashboard(fort)

    def _open_guide(self):
        if getattr(self, "_transition_busy", False):
            return
        self._transition_view(self._open_guide_now)

    def _open_guide_now(self):
        fort = self.selected_fort
        if not fort:
            return
        self._guide_return_view = self.current_view
        self._remove_details_scroll_bindings()
        if self._guide_page is not None:
            self._guide_page.destroy()
        if self._collection_page is not None:
            self._collection_page.pack_forget()
        self._show_content_surface()

        page = tk.Frame(self, bg=COLORS["cream"])
        self._guide_page = page
        page.pack(fill="both", expand=True)
        guide_header = tk.Frame(page, bg=COLORS["forest"], padx=26, pady=12)
        guide_header.pack(fill="x")
        tk.Button(
            guide_header, text="‹  Back to fort", command=self._close_guide,
            bg=COLORS["forest"], fg=COLORS["white"], activebackground="#456D55",
            activeforeground=COLORS["white"], relief="flat", font=("Segoe UI", 10, "bold"),
            cursor="hand2").pack(side="left")
        tk.Label(guide_header, text="HISTORY & HIGHLIGHTS", bg=COLORS["forest"],
                 fg="#E7D6B5", font=("Segoe UI", 9, "bold")).pack(side="right")

        wrapper = tk.Frame(page, bg=COLORS["cream"])
        wrapper.pack(fill="both", expand=True)
        canvas = tk.Canvas(wrapper, bg=COLORS["cream"], highlightthickness=0)
        self._details_canvas = canvas
        scrollbar = ttk.Scrollbar(wrapper, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self._guide_content = tk.Frame(canvas, bg=COLORS["cream"])
        self._guide_window_id = canvas.create_window((0, 0), window=self._guide_content, anchor="nw")
        self._guide_content.bind(
            "<Configure>", lambda _event: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", self._resize_guide_content)
        self._guide_title_label = None
        self._render_guide(fort)
        self._set_active_navigation("guide")
        self.bind("<Escape>", lambda _event: self._close_guide())

    def _resize_guide_content(self, event):
        canvas = self._details_canvas
        if canvas is None:
            return
        canvas.itemconfigure(self._guide_window_id, width=event.width)
        padding = max(14, min(42, int(event.width * .04)))
        self._guide_inner.configure(padx=padding)
        photo = getattr(self, "_guide_photo_source", None)
        image_label = getattr(self, "_guide_banner_label", None)
        if photo is not None and image_label is not None and ImageTk is not None:
            image_width = max(1, min(1120, event.width - padding * 2))
            if image_width != getattr(self, "_details_photo_width", None):
                image_height = max(1, int(image_width * .34))
                banner = ImageOps.fit(photo, (image_width, image_height), method=Image.Resampling.LANCZOS)
                self._details_photo = ImageTk.PhotoImage(banner, master=self)
                self._details_photo_width = image_width
                image_label.configure(image=self._details_photo)
        wrap_length = max(220, min(1100, event.width - padding * 2))
        for label in getattr(self, "_guide_wrapped_labels", ()):
            label.configure(wraplength=wrap_length)
        title = getattr(self, "_guide_title_label", None)
        if title is not None:
            title.configure(font=("Georgia", 23 if event.width < 620 else 28, "bold"))

    def _render_guide(self, fort):
        for child in self._guide_content.winfo_children():
            child.destroy()
        self._guide_wrapped_labels = []
        self._guide_photo_source = self._photo_for(fort)
        self._details_photo_width = None
        self._guide_banner_label = None

        content = tk.Frame(self._guide_content, bg=COLORS["cream"], padx=42, pady=20)
        self._guide_inner = content
        content.pack(fill="x")
        if self._guide_photo_source is not None and ImageTk is not None:
            self._guide_banner_label = tk.Label(content, bg=COLORS["sand"], bd=0)
            self._guide_banner_label.pack(fill="x", pady=(0, 16))

        self._guide_title_label = tk.Label(
            content, text=fort.get("name", "Fort"), bg=COLORS["cream"],
            fg=COLORS["terracotta"], font=("Georgia", 28, "bold"), anchor="w")
        self._guide_title_label.pack(anchor="w")
        tk.Label(content, text=fort.get("marathi_name", ""), bg=COLORS["cream"],
                 fg=COLORS["forest"], font=("Nirmala UI", 14), anchor="w").pack(anchor="w", pady=(2, 4))
        tagline = tk.Label(content, text=fort.get("tagline", ""), bg=COLORS["cream"],
                           fg="#746457", font=("Georgia", 11, "italic"), anchor="w", justify="left")
        tagline.pack(anchor="w", fill="x", pady=(0, 14))
        self._guide_wrapped_labels.append(tagline)

        facts = tk.Label(
            content,
            text=(f"{fort.get('district', '—')} district   ·   "
                  f"{fort.get('kind', 'fort').title()} fort   ·   "
                  f"{fort.get('elevation_m', '—')} m   ·   Visit: {fort.get('allow_time', '—')}"),
            bg=COLORS["sand"], fg=COLORS["text"], font=("Segoe UI", 10, "bold"),
            padx=14, pady=13, anchor="w", justify="left")
        facts.pack(fill="x", pady=(0, 8))
        self._guide_wrapped_labels.append(facts)

        def section(title, text):
            tk.Label(content, text=title, bg=COLORS["cream"], fg=COLORS["terracotta"],
                     font=("Georgia", 16, "bold")).pack(anchor="w", pady=(17, 5))
            label = tk.Label(content, text=text, bg=COLORS["cream"], fg=COLORS["text"],
                             font=("Segoe UI", 10), justify="left", anchor="w")
            label.pack(anchor="w", fill="x")
            self._guide_wrapped_labels.append(label)

        section("History", fort.get("significance", "History information is not available yet."))
        if fort.get("moments"):
            section("Moments in history", "\n\n".join(
                f"{item.get('year', '')}  ·  {item.get('title', '')}\n{item.get('text', '')}"
                for item in fort["moments"]))
        if fort.get("highlights"):
            section("Places to explore", "\n\n".join(
                f"{item.get('label', '')}\n{item.get('text', '')}"
                for item in fort["highlights"]))
        section("Getting there", fort.get("getting_up", "Route information is not available yet."))
        section("Before you go",
                f"Suggested time: {fort.get('allow_time', '—')}\n\n"
                f"Safety: {fort.get('safety', 'Follow local guidance and take care on the trail.')}")
        tk.Button(
            content, text="Open location in Google Maps ↗", command=self._open_selected_map,
            bg=COLORS["forest"], fg=COLORS["white"], activebackground="#456D55",
            activeforeground=COLORS["white"], relief="flat", padx=14, pady=9,
            cursor="hand2").pack(anchor="w", pady=(20, 24))

        if self.current_location:
            self._display_fort_distance()
        self._enable_details_trackpad_scroll(self._guide_content)
        self._details_canvas.yview_moveto(0)

    def _close_guide(self):
        if getattr(self, "_transition_busy", False):
            return
        self._transition_view(self._close_guide_now)

    def _close_guide_now(self):
        self._remove_details_scroll_bindings()
        if self._guide_page is not None:
            self._guide_page.destroy()
            self._guide_page = None
        self._details_canvas = None
        if self._guide_return_view == "fort_dashboard":
            self._show_fort_dashboard_now(self.selected_fort)
        elif self._guide_return_view == "collection":
            self._open_collection()
        else:
            self._show_home_now()

    def _enable_details_trackpad_scroll(self, container):
        tag = f"FortGuideScroll{id(self)}"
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
        if self._details_canvas is None or self._guide_page is None:
            return
        if getattr(event, "num", None) == 4:
            direction, steps = -1, 1
        elif getattr(event, "num", None) == 5:
            direction, steps = 1, 1
        else:
            delta = getattr(event, "delta", 0)
            direction = -1 if delta > 0 else 1
            steps = max(1, int(abs(delta) / 120))
        self._details_canvas.yview_scroll(direction * steps, "units")
        return "break"

    def _remove_details_scroll_bindings(self):
        tag = self._details_scroll_tag
        if tag:
            for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                self.unbind_class(tag, sequence)
            self._details_scroll_tag = None
