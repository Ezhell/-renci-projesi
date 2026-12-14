"""Uygulama genelinde ortak renk paleti ve ttk stil yapılandırması."""

import tkinter as tk
from tkinter import ttk

BG_APP = "#F4F6FA"
BG_CARD = "#FFFFFF"
BG_HEADER = "#1E3A5F"
ACCENT = "#2563EB"
ACCENT_HOVER = "#1D4ED8"
SUCCESS = "#15803D"
SUCCESS_BG = "#DCFCE7"
DANGER = "#B91C1C"
DANGER_BG = "#FEE2E2"
WARNING = "#B45309"
TEXT_PRIMARY = "#0F172A"
TEXT_MUTED = "#475569"
BORDER = "#CBD5E1"

FONT_TITLE = ("Segoe UI", 16, "bold")
FONT_SUBTITLE = ("Segoe UI", 10)
FONT_SECTION = ("Segoe UI", 11, "bold")
FONT_BODY = ("Segoe UI", 10)
FONT_BODY_BOLD = ("Segoe UI", 10, "bold")
FONT_STAT = ("Segoe UI", 20, "bold")


def apply_theme(root: tk.Misc) -> ttk.Style:
    """Ttk widget'ları için tutarlı bir görünüm uygular."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure("App.TFrame", background=BG_APP)
    style.configure("Card.TFrame", background=BG_CARD, relief="flat")
    style.configure("TLabel", background=BG_APP, foreground=TEXT_PRIMARY, font=FONT_BODY)
    style.configure("Card.TLabel", background=BG_CARD, foreground=TEXT_PRIMARY, font=FONT_BODY)
    style.configure("Muted.TLabel", background=BG_APP, foreground=TEXT_MUTED, font=FONT_SUBTITLE)
    style.configure("CardMuted.TLabel", background=BG_CARD, foreground=TEXT_MUTED, font=FONT_SUBTITLE)
    style.configure("Section.TLabel", background=BG_CARD, foreground=BG_HEADER, font=FONT_SECTION)

    style.configure(
        "Primary.TButton",
        font=FONT_BODY_BOLD,
        padding=(12, 7),
        background=ACCENT,
        foreground="#FFFFFF",
    )
    style.map(
        "Primary.TButton",
        background=[("active", ACCENT_HOVER), ("pressed", ACCENT_HOVER)],
        foreground=[("disabled", "#CBD5E1")],
    )

    style.configure("Secondary.TButton", font=FONT_BODY, padding=(10, 6))
    style.configure("Danger.TButton", font=FONT_BODY_BOLD, padding=(10, 6))

    style.configure(
        "Treeview",
        background=BG_CARD,
        foreground=TEXT_PRIMARY,
        fieldbackground=BG_CARD,
        rowheight=28,
        font=FONT_BODY,
    )
    style.configure(
        "Treeview.Heading",
        background=BG_HEADER,
        foreground="#FFFFFF",
        font=FONT_BODY_BOLD,
        padding=(6, 6),
    )
    style.map(
        "Treeview.Heading",
        background=[("active", ACCENT)],
    )
    return style
