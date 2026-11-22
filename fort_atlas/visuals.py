"""Optional Pillow image helpers shared by the UI modules."""
try:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps, ImageTk
except ImportError:  # Vector fallback keeps the rest of the app usable.
    Image = ImageDraw = ImageEnhance = ImageFilter = ImageOps = ImageTk = None
