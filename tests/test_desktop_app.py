import unittest

from app import TrekWithMeApp, load_forts
from distance_calc import haversine_distance


class DesktopAtlasTests(unittest.TestCase):
    def test_local_catalog_loads_forts_and_marathi_names(self):
        forts = load_forts()
        self.assertEqual(len(forts), 12)
        self.assertEqual(forts[0]["id"], "lohagad")
        self.assertIn("लोहगड", forts[0]["marathi_name"])
        self.assertTrue({"torna", "purandar", "visapur", "tikona"}.issubset({fort["id"] for fort in forts}))

    def test_distance_calculation(self):
        self.assertEqual(haversine_distance(18.5204, 73.8567, 18.7089, 73.4767), 45.2)

    def test_desktop_window_initializes_with_a_fort_selected(self):
        window = TrekWithMeApp()
        try:
            window.update_idletasks()
            self.assertIsNotNone(window.selected_fort)
            self.assertEqual(window.selected_fort["id"], "lohagad")
            self.assertIsNotNone(window.hero_image)
            self.assertTrue(all(window._photo_for(fort) is not None for fort in window.forts))
            window._step_fort(1)
            self.assertEqual(window.selected_fort["id"], "raigad")
            window.kind_var.set("Sea forts")
            window.update_idletasks()
            self.assertEqual([fort["id"] for fort in window.filtered_forts], ["sindhudurg"])
        finally:
            window.destroy()

    def test_intro_finishes_and_side_panels_slide_into_view(self):
        window = TrekWithMeApp()
        try:
            window.after(1900, window.quit)
            window.mainloop()
            self.assertEqual(window._panel_progress, 10)
            self.assertIsNone(window._intro_window)
        finally:
            window.destroy()


if __name__ == "__main__":
    unittest.main()
