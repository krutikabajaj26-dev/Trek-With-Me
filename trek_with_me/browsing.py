"""Dashboard and fort selection navigation."""

import webbrowser


class BrowsingMixin:
    def _show_discover(self):
        self._transition_view(self._show_home_now)

    def _show_home_now(self):
        self._remove_details_scroll_bindings()
        if self._guide_page is not None:
            self._guide_page.destroy()
            self._guide_page = None
        if self._collection_page is not None:
            self._collection_page.pack_forget()
        self.selected_fort = self.featured_fort
        self._show_immersive_surface()
        self.current_view = "home"
        self._set_active_navigation("home")
        self._draw_hero()

    def _focus_search(self):
        self._show_discover()

    def _focus_collection(self):
        self._transition_view(self._open_collection)

    def _show_fort_dashboard(self, fort):
        if not fort:
            return
        self._transition_view(lambda: self._show_fort_dashboard_now(fort))

    def _show_fort_dashboard_now(self, fort):
        self._remove_details_scroll_bindings()
        if self._guide_page is not None:
            self._guide_page.destroy()
            self._guide_page = None
        if self._collection_page is not None:
            self._collection_page.pack_forget()
        self.selected_fort = fort
        self._show_immersive_surface()
        self.current_view = "fort_dashboard"
        self._set_active_navigation("collection")
        self._draw_hero()

    def _open_distance_collection(self):
        self._transition_view(self._open_collection)
        self.after(220, self._track_distance)

    def _open_selected_map(self):
        if not self.selected_fort:
            return
        latitude, longitude = self.selected_fort.get("lat"), self.selected_fort.get("lon")
        if latitude is None or longitude is None:
            return
        if self.current_location:
            origin_lat = self.current_location["latitude"]
            origin_lon = self.current_location["longitude"]
            url = ("https://www.google.com/maps/dir/?api=1&"
                   f"origin={origin_lat},{origin_lon}&destination={latitude},{longitude}")
        else:
            url = f"https://www.google.com/maps/search/?api=1&query={latitude},{longitude}"
        webbrowser.open(url)
