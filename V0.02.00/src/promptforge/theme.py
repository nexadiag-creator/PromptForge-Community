"""PromptForge — Theme constants."""

DARK_BG = "#0d1117"
DARKER_BG = "#06090e"
SURFACE = "#161b22"
BORDER = "#21262d"
ACCENT = "#58a6ff"
# CSS uses #RRGGBBAA, while QColor parses 8-digit hex as #AARRGGBB.
# Keep both spellings of the same colour so stylesheets and QColor agree.
ACCENT_GLOW = "#58a6ff33"  # CSS: #58a6ff at 0x33 alpha
ACCENT_GLOW_QT = "#3358a6ff"  # Qt: same colour, alpha first
GREEN = "#3fb950"
ORANGE = "#d29922"
RED = "#f85149"
TEXT = "#e6edf3"
TEXT_DIM = "#8b949e"
TEXT_MUTED = "#484f58"
HEADING = "#f0f6fc"
FONT_FAMILY = "'Segoe UI', 'SF Pro Display', -apple-system, sans-serif"
MONO = "'Cascadia Code', 'JetBrains Mono', 'Consolas', monospace"
