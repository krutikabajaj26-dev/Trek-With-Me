"""Fort browsing behavior for Trek With Me."""

import tkinter as tk
from .config import COLORS
from .visuals import Image, ImageOps, ImageTk


class BrowsingMixin:
    def _populate_list(self):
        self.fort_list.delete(0, tk.END)
        for fort in self.filtered_forts:
            self.fort_list.insert(tk.END, f"{fort.get('name', 'Fort')}   ·   {fort.get('district', '')}")
        self.fort_list.configure(height=max(1, min(8, len(self.filtered_forts))))
        self.result_count.configure(text=f"{len(self.filtered_forts)} forts shown · {len({f.get('district') for f in self.forts})} districts")
    def _filter(self, *_args):
        query = self.search_var.get().strip().casefold()
        if query == self.search_hint.casefold():
            query = ""
        kind = self.kind_var.get()
        district = self.district_var.get()
        self.filtered_forts = [fort for fort in self.forts
            if (not query or query in fort.get("name", "").casefold() or query in fort.get("district", "").casefold() or query in fort.get("marathi_name", "").casefold() or query in fort.get("tagline", "").casefold())
            and (kind == "All types" or fort.get("kind", "").casefold() == kind.removesuffix(" forts").casefold())
            and (district == "All districts" or fort.get("district") == district)]
        self._populate_list()
        if self.filtered_forts:
            self.fort_list.selection_set(0)
            self._show_fort(self.filtered_forts[0])
        else:
            self._show_fort(None)
    def _select(self, _event=None):
        chosen = self.fort_list.curselection()
        if chosen:
            self._show_fort(self.filtered_forts[chosen[0]])
    def _select_fort(self, fort):
        self.kind_var.set("All types")
        self.district_var.set("All districts")
        self.search_var.set("")
        self.search_entry.configure(fg=COLORS["white"])
        self.filtered_forts = list(self.forts)
        self._populate_list()
        index = self.forts.index(fort)
        self.fort_list.selection_clear(0, tk.END)
        self.fort_list.selection_set(index)
        self.fort_list.see(index)
        self._show_fort(fort)
    def _step_fort(self, direction):
        if not self.filtered_forts:
            return
        try:
            index = self.filtered_forts.index(self.selected_fort)
        except ValueError:
            index = 0
        self._select_fort(self.filtered_forts[(index+direction) % len(self.filtered_forts)])
    def _show_fort(self, fort):
        self.selected_fort = fort
        if fort is None:
            self.summary_name.configure(text="No matching fort")
            self.summary_marathi.configure(text="")
            self.summary_tagline.configure(text="Try a different name or district.")
            self.summary_facts.configure(text="")
            self.summary_safety.configure(text="")
            self.photo_label.configure(image="", text="No image", fg=COLORS["muted"])
            self.side_photo = None
            self.distance_status.configure(text="Choose a fort to see its distance.")
        else:
            self.summary_name.configure(text=fort.get("name", "Fort"))
            self.summary_marathi.configure(text=fort.get("marathi_name", ""))
            self.summary_tagline.configure(text=fort.get("tagline", ""))
            self.summary_facts.configure(text=f"{fort.get('district', '—')} district\n{fort.get('kind', 'fort').title()} fort  ·  {fort.get('elevation_m', '—')} m\nVisit: {fort.get('allow_time', '—')}")
            self.summary_safety.configure(text=f"BEFORE YOU GO\n{fort.get('safety', 'Follow local guidance on the trail.')}")
            if self.current_location:
                self._display_fort_distance()
            else:
                self.distance_status.configure(text="Approximate straight-line distance · uses internet location")
            photo = self._photo_for(fort)
            if photo is not None:
                thumbnail = ImageOps.fit(photo, (252, 130), method=Image.Resampling.LANCZOS)
                self.side_photo = ImageTk.PhotoImage(thumbnail)
                self.photo_label.configure(image=self.side_photo, text="")
            else:
                self.side_photo = None
                self.photo_label.configure(image="", text="Fort photograph unavailable", fg=COLORS["muted"], height=7)
        if hasattr(self, "hero"):
            for panel in (getattr(self, "left_panel", None), getattr(self, "right_panel", None)):
                if panel is not None and panel.winfo_width() > 5 and panel.winfo_height() > 5:
                    self._draw_glass_panel(panel, panel.winfo_width(), panel.winfo_height())
            self._draw_hero()
    def _focus_search(self):
        self.search_entry.focus_set()
        self._clear_search_hint()
    def _clear_search_hint(self, _event=None):
        if self.search_var.get() == self.search_hint:
            self.search_var.set("")
            self.search_entry.configure(fg=COLORS["white"])
    def _restore_search_hint(self, _event=None):
        if not self.search_var.get().strip():
            self.search_var.set(self.search_hint)
            self.search_entry.configure(fg=COLORS["muted"])
    def _focus_collection(self):
        self.fort_list.focus_set()
        if self.filtered_forts:
            self.fort_list.selection_set(0)
    def _open_selected_map(self):
        if self.selected_fort:
            lat, lon = self.selected_fort.get("lat"), self.selected_fort.get("lon")
            if lat is not None and lon is not None:
                if self.current_location:
                    origin_lat, origin_lon = self.current_location["latitude"], self.current_location["longitude"]
                    url = f"https://www.google.com/maps/dir/?api=1&origin={origin_lat},{origin_lon}&destination={lat},{lon}"
                else:
                    url = f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"
                webbrowser.open(url)
