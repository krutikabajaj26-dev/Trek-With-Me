"""Location and distance behavior for Trek With Me."""

import json
import threading
import tkinter as tk
import urllib.request
import webbrowser
from .config import COLORS
from distance_calc import haversine_distance


class LocationMixin:
    def _track_distance(self):
        if not self.selected_fort:
            return
        self._distance_request_id += 1
        request_id = self._distance_request_id
        self.distance_status.configure(text="Finding your approximate internet location…")
        self.distance_nav.configure(state="disabled")
        self.track_distance_button.configure(state="disabled")
        threading.Thread(target=self._lookup_location, args=(request_id,), daemon=True).start()
    def _lookup_location(self, request_id):
        errors = []
        endpoints = (
            ("https://ipapi.co/json/", "ipapi"),
            ("https://ipwho.is/", "ipwho"),
        )
        result = None
        for url, provider in endpoints:
            try:
                request = urllib.request.Request(
                    url,
                    headers={"User-Agent": "TrekWithMe/1.0", "Accept": "application/json"},
                )
                with urllib.request.urlopen(request, timeout=5) as response:
                    data = json.loads(response.read().decode("utf-8"))
                if provider == "ipwho" and not data.get("success", False):
                    raise ValueError(data.get("message", "Location lookup was unsuccessful"))
                latitude = float(data["latitude"])
                longitude = float(data["longitude"])
                if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
                    raise ValueError("Location service returned invalid coordinates")
                if provider == "ipapi" and data.get("error"):
                    raise ValueError(data.get("reason", "Location lookup was unsuccessful"))
                place = ", ".join(part for part in (data.get("city"), data.get("region"), data.get("country_name") or data.get("country")) if part)
                result = {"latitude": latitude, "longitude": longitude, "place": place or "approximate internet location"}
                break
            except Exception as exc:
                errors.append(f"{provider}: {exc}")
        error = None if result else "; ".join(errors)
        try:
            self.after(0, lambda: self._finish_distance_lookup(request_id, result, error))
        except tk.TclError:
            pass
    def _finish_distance_lookup(self, request_id, location, error):
        if request_id != self._distance_request_id or not self.winfo_exists():
            return
        self.distance_nav.configure(state="normal")
        self.track_distance_button.configure(state="normal")
        if error:
            self.distance_status.configure(text="Couldn't find your location online. Try again or enter coordinates manually.")
            self.manual_location_button.pack(fill="x", padx=12, pady=(0, 6), before=self.history_button)
            return
        self.current_location = location
        self.manual_location_button.pack_forget()
        self._display_fort_distance()
    def _display_fort_distance(self):
        fort = self.selected_fort
        if not fort or not self.current_location:
            return
        distance = haversine_distance(
            self.current_location["latitude"], self.current_location["longitude"],
            fort["lat"], fort["lon"],
        )
        place = self.current_location.get("place", "approximate internet location")
        self.distance_status.configure(
            text=f"~{distance:,.1f} km straight-line from {place}\nIP location is approximate. Maps opens a route."
        )
    def _open_manual_location(self):
        dialog = tk.Toplevel(self)
        dialog.title("Set your starting point")
        dialog.geometry("440x330")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.configure(bg=COLORS["cream"])
        body = tk.Frame(dialog, bg=COLORS["cream"], padx=24, pady=20)
        body.pack(fill="both", expand=True)
        tk.Label(body, text="Set your starting point", bg=COLORS["cream"], fg=COLORS["terracotta"],
                 font=("Georgia", 19, "bold")).pack(anchor="w")
        tk.Label(body, text="Enter latitude and longitude for a more precise distance. In Google Maps, right-click your location and copy the first two numbers.",
                 bg=COLORS["cream"], fg=COLORS["text"], font=("Segoe UI", 9),
                 wraplength=380, justify="left").pack(anchor="w", pady=(5, 16))
        fields = tk.Frame(body, bg=COLORS["cream"])
        fields.pack(fill="x")
        tk.Label(fields, text="Latitude", bg=COLORS["cream"], fg=COLORS["text"],
                 font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w", padx=(0, 12), pady=5)
        latitude_entry = tk.Entry(fields, bg=COLORS["white"], fg=COLORS["text"], relief="flat", font=("Segoe UI", 10))
        latitude_entry.grid(row=0, column=1, sticky="ew", pady=5, ipady=5)
        tk.Label(fields, text="Longitude", bg=COLORS["cream"], fg=COLORS["text"],
                 font=("Segoe UI", 9, "bold")).grid(row=1, column=0, sticky="w", padx=(0, 12), pady=5)
        longitude_entry = tk.Entry(fields, bg=COLORS["white"], fg=COLORS["text"], relief="flat", font=("Segoe UI", 10))
        longitude_entry.grid(row=1, column=1, sticky="ew", pady=5, ipady=5)
        fields.grid_columnconfigure(1, weight=1)
        error_label = tk.Label(body, text="", bg=COLORS["cream"], fg=COLORS["terracotta"],
                               font=("Segoe UI", 9), anchor="w")
        error_label.pack(fill="x", pady=(6, 0))

        def save_location():
            try:
                latitude = float(latitude_entry.get().strip())
                longitude = float(longitude_entry.get().strip())
                if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
                    raise ValueError
            except ValueError:
                error_label.configure(text="Enter valid coordinates (latitude −90 to 90; longitude −180 to 180).")
                return
            self.current_location = {"latitude": latitude, "longitude": longitude, "place": "your entered location"}
            self._display_fort_distance()
            self.manual_location_button.pack_forget()
            dialog.destroy()

        tk.Button(body, text="Save starting point", command=save_location, bg=COLORS["forest"],
                  fg=COLORS["white"], activebackground="#456D55", activeforeground=COLORS["white"],
                  relief="flat", padx=14, pady=9, cursor="hand2").pack(anchor="w", pady=(14, 0))
        latitude_entry.focus_set()
