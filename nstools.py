import colorsys
import ctypes
import math
import os
import random
import signal
import threading
import time
import tkinter as tk
import traceback
import uuid
import winreg
from ctypes import wintypes

try:
    import winsound
except Exception:
    winsound = None

import customtkinter as ctk
import win32api
import win32con
import win32gui
import win32process
from PIL import Image, ImageDraw, ImageFont, ImageTk

BG = "#18181A"
CARD_BG = "#222225"
CARD_BORDER = "#2E2E32"
PANEL_BG = "#1B1B1E"
TEXT = "#FFFFFF"
MUTED = "#8A8A90"
DIM = "#6E6E75"
TRACK = "#3A3A3F"
WARN = "#C9A86A"
SPLASH_BG = "#121214"
SPLASH_BORDER = "#34343A"

PARTICLE_COLORS = ("#3A3A40", "#55555E", "#7A7A85", "#A0A0AA")

FADE_ATTRS = {
    "CTkLabel": ("text_color",),
    "CTkButton": ("fg_color", "border_color", "text_color"),
    "CTkFrame": ("fg_color", "border_color"),
    "CTkSlider": ("fg_color", "progress_color", "button_color"),
    "CTkSwitch": ("fg_color", "progress_color", "button_color"),
}


def mix_color(color_a, color_b, t):
    a = color_a.lstrip("#")
    b = color_b.lstrip("#")
    channels = []
    for i in range(3):
        start = int(a[i * 2 : i * 2 + 2], 16)
        end = int(b[i * 2 : i * 2 + 2], 16)
        channels.append(int(round(start + (end - start) * t)))
    return "#{:02x}{:02x}{:02x}".format(*channels)

LVM_GETITEMCOUNT = 0x1004
LVM_SETITEMPOSITION = 0x100F
LVM_GETITEMPOSITION = 0x1010
LVM_SETEXTENDEDLISTVIEWSTYLE = 0x1036
LVM_GETEXTENDEDLISTVIEWSTYLE = 0x1037
LVM_GETITEMSPACING = 0x1033
LVS_EX_SNAPTOGRID = 0x00080000

SW_HIDE = 0
SW_SHOW = 5
SMTO_ABORTIFHUNG = 0x0002
ENGINE_TIMEOUT = 400
PROCESS_VM_OPERATION = 0x0008
PROCESS_VM_READ = 0x0010
PROCESS_VM_WRITE = 0x0020
MEM_COMMIT = 0x1000
MEM_RESERVE = 0x2000
MEM_RELEASE = 0x8000
PAGE_READWRITE = 0x04

SM_CXSCREEN = 0
SM_CYSCREEN = 1
SM_XVIRTUALSCREEN = 76
SM_YVIRTUALSCREEN = 77
SM_CXVIRTUALSCREEN = 78
SM_CYVIRTUALSCREEN = 79
SPI_GETWORKAREA = 0x0030

ICON_CENTER = 36.0
FRICTION = 0.88
BOUNCE = 0.55
EDGE_MARGIN = 96.0

LRESULT = ctypes.c_ssize_t
WPARAM = ctypes.c_size_t
LPARAM = ctypes.c_ssize_t

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

user32.SendMessageTimeoutW.argtypes = [
    wintypes.HWND,
    wintypes.UINT,
    WPARAM,
    LPARAM,
    wintypes.UINT,
    wintypes.UINT,
    ctypes.POINTER(ctypes.c_size_t),
]
user32.SendMessageTimeoutW.restype = LRESULT

user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, WPARAM, LPARAM]
user32.PostMessageW.restype = wintypes.BOOL

user32.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
user32.GetCursorPos.restype = wintypes.BOOL

user32.ScreenToClient.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
user32.ScreenToClient.restype = wintypes.BOOL

user32.IsWindow.argtypes = [wintypes.HWND]
user32.IsWindow.restype = wintypes.BOOL

kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel32.OpenProcess.restype = wintypes.HANDLE

kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.CloseHandle.restype = wintypes.BOOL

kernel32.VirtualAllocEx.argtypes = [
    wintypes.HANDLE,
    ctypes.c_void_p,
    ctypes.c_size_t,
    wintypes.DWORD,
    wintypes.DWORD,
]
kernel32.VirtualAllocEx.restype = ctypes.c_void_p

kernel32.VirtualFreeEx.argtypes = [
    wintypes.HANDLE,
    ctypes.c_void_p,
    ctypes.c_size_t,
    wintypes.DWORD,
]
kernel32.VirtualFreeEx.restype = wintypes.BOOL

kernel32.ReadProcessMemory.argtypes = [
    wintypes.HANDLE,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.c_size_t,
    ctypes.POINTER(ctypes.c_size_t),
]
kernel32.ReadProcessMemory.restype = wintypes.BOOL

kernel32.WriteProcessMemory.argtypes = [
    wintypes.HANDLE,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.c_size_t,
    ctypes.POINTER(ctypes.c_size_t),
]
kernel32.WriteProcessMemory.restype = wintypes.BOOL

user32.GetSystemMetrics.argtypes = [ctypes.c_int]
user32.GetSystemMetrics.restype = ctypes.c_int

user32.SystemParametersInfoW.argtypes = [
    wintypes.UINT,
    wintypes.UINT,
    ctypes.POINTER(wintypes.RECT),
    wintypes.UINT,
]
user32.SystemParametersInfoW.restype = wintypes.BOOL

user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
user32.ShowWindow.restype = wintypes.BOOL

user32.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
user32.ClientToScreen.restype = wintypes.BOOL

user32.SetWindowPos.argtypes = [
    wintypes.HWND,
    wintypes.HWND,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    wintypes.UINT,
]
user32.SetWindowPos.restype = wintypes.BOOL

user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
user32.GetAsyncKeyState.restype = ctypes.c_short

user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.GetWindowRect.restype = wintypes.BOOL

user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.GetClientRect.restype = wintypes.BOOL

winmm = ctypes.WinDLL("winmm")
gdi32 = ctypes.WinDLL("gdi32")
shell32 = ctypes.WinDLL("shell32")

KEY_RGB = (1, 2, 3)
KEY_HEX = "#010203"

LVM_GETITEMTEXTW = 0x1073
LVIF_TEXT = 0x0001
SHGFI_ICON = 0x00000100
SHGFI_LARGEICON = 0x00000000
SHGFI_SYSICONINDEX = 0x00004000
SHIL_EXTRALARGE = 2
SHIL_JUMBO = 4


class LVITEMW(ctypes.Structure):
    _fields_ = [
        ("mask", wintypes.UINT),
        ("iItem", ctypes.c_int),
        ("iSubItem", ctypes.c_int),
        ("state", wintypes.UINT),
        ("stateMask", wintypes.UINT),
        ("pszText", ctypes.c_void_p),
        ("cchTextMax", ctypes.c_int),
        ("iImage", ctypes.c_int),
        ("lParam", ctypes.c_ssize_t),
        ("iIndent", ctypes.c_int),
        ("iGroupId", ctypes.c_int),
        ("cColumns", wintypes.UINT),
        ("puColumns", ctypes.c_void_p),
        ("piColFmt", ctypes.c_void_p),
        ("iGroup", ctypes.c_int),
    ]


class SHFILEINFOW(ctypes.Structure):
    _fields_ = [
        ("hIcon", wintypes.HICON),
        ("iIcon", ctypes.c_int),
        ("dwAttributes", wintypes.DWORD),
        ("szDisplayName", wintypes.WCHAR * 260),
        ("szTypeName", wintypes.WCHAR * 80),
    ]


class ICONINFO(ctypes.Structure):
    _fields_ = [
        ("fIcon", wintypes.BOOL),
        ("xHotspot", wintypes.DWORD),
        ("yHotspot", wintypes.DWORD),
        ("hbmMask", wintypes.HBITMAP),
        ("hbmColor", wintypes.HBITMAP),
    ]


class BITMAP(ctypes.Structure):
    _fields_ = [
        ("bmType", ctypes.c_long),
        ("bmWidth", ctypes.c_long),
        ("bmHeight", ctypes.c_long),
        ("bmWidthBytes", ctypes.c_long),
        ("bmPlanes", wintypes.WORD),
        ("bmBitsPixel", wintypes.WORD),
        ("bmBits", ctypes.c_void_p),
    ]


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD),
        ("biWidth", ctypes.c_long),
        ("biHeight", ctypes.c_long),
        ("biPlanes", wintypes.WORD),
        ("biBitCount", wintypes.WORD),
        ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD),
        ("biXPelsPerMeter", ctypes.c_long),
        ("biYPelsPerMeter", ctypes.c_long),
        ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]


user32.GetIconInfo.argtypes = [wintypes.HICON, ctypes.POINTER(ICONINFO)]
user32.GetIconInfo.restype = wintypes.BOOL
user32.DestroyIcon.argtypes = [wintypes.HICON]
user32.DestroyIcon.restype = wintypes.BOOL

gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
gdi32.CreateCompatibleDC.restype = wintypes.HDC
gdi32.DeleteDC.argtypes = [wintypes.HDC]
gdi32.DeleteDC.restype = wintypes.BOOL
gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
gdi32.SelectObject.restype = wintypes.HGDIOBJ
gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
gdi32.DeleteObject.restype = wintypes.BOOL
gdi32.GetObjectW.argtypes = [wintypes.HGDIOBJ, ctypes.c_int, ctypes.c_void_p]
gdi32.GetObjectW.restype = ctypes.c_int
gdi32.GetDIBits.argtypes = [
    wintypes.HDC,
    wintypes.HBITMAP,
    wintypes.UINT,
    wintypes.UINT,
    ctypes.c_void_p,
    ctypes.c_void_p,
    wintypes.UINT,
]
gdi32.GetDIBits.restype = ctypes.c_int

shell32.SHGetFileInfoW.argtypes = [
    wintypes.LPCWSTR,
    wintypes.DWORD,
    ctypes.POINTER(SHFILEINFOW),
    wintypes.UINT,
    wintypes.UINT,
]
shell32.SHGetFileInfoW.restype = ctypes.c_size_t

shell32.SHGetImageList.argtypes = [
    ctypes.c_int,
    ctypes.c_void_p,
    ctypes.POINTER(ctypes.c_void_p),
]
shell32.SHGetImageList.restype = ctypes.c_long


def _bitmap_to_rgba(hbitmap):
    """Copy an HBITMAP into a PIL image, releasing every GDI object."""
    if not hbitmap:
        return None
    bitmap = BITMAP()
    if not gdi32.GetObjectW(
        hbitmap, ctypes.sizeof(bitmap), ctypes.byref(bitmap)
    ):
        return None
    width = int(bitmap.bmWidth)
    height = int(bitmap.bmHeight)
    if width <= 0 or height <= 0 or width > 4096 or height > 4096:
        return None

    screen_dc = user32.GetDC(0)
    if not screen_dc:
        return None
    mem_dc = gdi32.CreateCompatibleDC(screen_dc)
    if not mem_dc:
        user32.ReleaseDC(0, screen_dc)
        return None
    try:
        header = BITMAPINFOHEADER()
        header.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        header.biWidth = width
        header.biHeight = -height
        header.biPlanes = 1
        header.biBitCount = 32
        header.biCompression = 0
        buf = ctypes.create_string_buffer(width * height * 4)
        got = gdi32.GetDIBits(
            mem_dc, hbitmap, 0, height, buf, ctypes.byref(header), 0
        )
        if got <= 0:
            return None
        return Image.frombytes(
            "RGBA", (width, height), buf.raw, "raw", "BGRA"
        )
    finally:
        gdi32.DeleteDC(mem_dc)
        user32.ReleaseDC(0, screen_dc)


def _mask_alpha(hbm_mask, width, height):
    if not hbm_mask:
        return None
    mask = _bitmap_to_rgba(hbm_mask)
    if mask is None:
        return None
    if mask.size != (width, height):
        mask = mask.resize((width, height), Image.NEAREST)
    gray = mask.convert("L")
    return gray.point(lambda value: 0 if value > 127 else 255)


def hicon_to_image(hicon):
    info = ICONINFO()
    if not hicon or not user32.GetIconInfo(hicon, ctypes.byref(info)):
        return None
    hbm_color = info.hbmColor
    hbm_mask = info.hbmMask
    try:
        image = _bitmap_to_rgba(hbm_color)
        if image is None:
            return None
        width, height = image.size
        if image.split()[3].getextrema()[1] == 0 and hbm_mask:
            alpha = _mask_alpha(hbm_mask, width, height)
            if alpha is not None:
                image.putalpha(alpha)
        return image
    finally:
        if hbm_color:
            gdi32.DeleteObject(hbm_color)
        if hbm_mask:
            gdi32.DeleteObject(hbm_mask)


def extract_file_icon(path):
    info = SHFILEINFOW()
    flags = SHGFI_ICON | SHGFI_LARGEICON
    result = shell32.SHGetFileInfoW(
        path, 0, ctypes.byref(info), ctypes.sizeof(info), flags
    )
    if not result or not info.hIcon:
        return None
    try:
        return hicon_to_image(info.hIcon)
    finally:
        user32.DestroyIcon(info.hIcon)


def extract_file_icon_hd(path):
    info = SHFILEINFOW()
    flags = SHGFI_SYSICONINDEX
    result = shell32.SHGetFileInfoW(
        path, 0, ctypes.byref(info), ctypes.sizeof(info), flags
    )
    if result:
        iid = (ctypes.c_char * 16).from_buffer_copy(
            uuid.UUID("46EB5926-582E-4017-9FDF-E8998DAA0950").bytes_le
        )
        for shil in (SHIL_JUMBO, SHIL_EXTRALARGE):
            piml = ctypes.c_void_p()
            try:
                hr = shell32.SHGetImageList(
                    shil, ctypes.byref(iid), ctypes.byref(piml)
                )
            except Exception:
                continue
            if hr != 0 or not piml:
                continue
            vtable = None
            try:
                vtable = ctypes.cast(
                    piml, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))
                ).contents
                get_icon = ctypes.WINFUNCTYPE(
                    ctypes.c_long,
                    ctypes.c_void_p,
                    ctypes.c_int,
                    ctypes.c_uint,
                    ctypes.POINTER(ctypes.c_void_p),
                )(vtable[10])
                hicon = ctypes.c_void_p()
                hr = get_icon(
                    piml, info.iIcon, 1, ctypes.byref(hicon)
                )
                if hr == 0 and hicon:
                    try:
                        image = hicon_to_image(hicon)
                    finally:
                        user32.DestroyIcon(hicon)
                    if image is not None and image.size[0] >= 48:
                        return image
            except Exception:
                pass
            finally:
                if vtable is not None:
                    try:
                        release = ctypes.WINFUNCTYPE(
                            ctypes.c_ulong, ctypes.c_void_p
                        )(vtable[2])
                        release(piml)
                    except Exception:
                        pass
    return extract_file_icon(path)


def _label_font(size=11):
    for name in ("segoeui.ttf", "arial.ttf", "tahoma.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    try:
        return ImageFont.load_default()
    except Exception:
        return None


def _wrap_label(draw, text, font, max_width, max_lines=2):
    words = text.split()
    if not words:
        return []
    lines = []
    current = ""
    for word in words:
        candidate = (current + " " + word).strip()
        if current and draw.textlength(candidate, font=font) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)

    truncated = len(lines) > max_lines
    lines = lines[:max_lines]
    if lines and (
        truncated or draw.textlength(lines[-1], font=font) > max_width
    ):
        last = lines[-1]
        while last and draw.textlength(last + "\u2026", font=font) > max_width:
            last = last[:-1]
        lines[-1] = last + "\u2026"
    return lines


def build_placeholder_icon():
    icon = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(icon)
    draw.rounded_rectangle(
        (7, 7, 57, 57),
        radius=13,
        fill=(62, 62, 70, 255),
        outline=(130, 130, 142, 255),
        width=1,
    )
    return icon


def build_icon_sprite(icon, label, scale=1.0):
    scale = max(0.8, min(2.0, float(scale)))
    width = max(80, int(round(110.0 * scale)))
    height = max(86, int(round(120.0 * scale)))
    glyph_size = max(32, int(round(64.0 * scale)))
    sprite = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    glyph = icon if icon is not None else build_placeholder_icon()
    if glyph.size != (glyph_size, glyph_size):
        glyph = glyph.resize((glyph_size, glyph_size), Image.LANCZOS)
    sprite.alpha_composite(
        glyph, ((width - glyph_size) // 2, max(1, int(round(2.0 * scale))))
    )

    font = _label_font(max(8, int(round(11.0 * scale))))
    if font is None:
        return sprite

    draw = ImageDraw.Draw(sprite)
    lines = _wrap_label(
        draw, label, font, max(40, int(round(98.0 * scale))), 2
    )
    y = int(round(70.0 * scale))
    shadow = max(1, int(round(scale)))
    line_step = max(9, int(round(15.0 * scale)))
    for line in lines:
        text_width = draw.textlength(line, font=font)
        x = (width - text_width) / 2.0
        draw.text(
            (x + shadow, y + shadow),
            line,
            font=font,
            fill=(0, 0, 0, 160),
        )
        draw.text((x, y), line, font=font, fill=(255, 255, 255, 235))
        y += line_step
    return sprite


def _draw_goose_frame(kind):
    image = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    white = (255, 255, 255, 255)
    shade = (226, 226, 232, 255)
    orange = (245, 166, 66, 255)
    dark = (24, 24, 28, 255)

    draw.ellipse((3, 8, 12, 13), fill=white)
    draw.rectangle((2, 9, 4, 11), fill=white)
    draw.rectangle((6, 9, 9, 11), fill=shade)

    if kind == "idle_look":
        draw.rectangle((10, 4, 12, 8), fill=white)
        draw.rectangle((10, 2, 13, 5), fill=white)
        draw.rectangle((13, 3, 15, 4), fill=orange)
        draw.point((12, 3), fill=dark)
        draw.rectangle((7, 13, 7, 14), fill=orange)
        draw.rectangle((9, 13, 9, 14), fill=orange)
    elif kind == "idle_peck":
        draw.rectangle((10, 6, 12, 10), fill=white)
        draw.rectangle((10, 9, 13, 12), fill=white)
        draw.rectangle((13, 11, 15, 12), fill=orange)
        draw.point((12, 10), fill=dark)
        draw.rectangle((7, 13, 7, 14), fill=orange)
        draw.rectangle((9, 13, 9, 14), fill=orange)
    elif kind == "drag_fall":
        draw.rectangle((10, 5, 12, 9), fill=white)
        draw.rectangle((10, 3, 13, 6), fill=white)
        draw.rectangle((13, 4, 15, 5), fill=orange)
        draw.point((12, 4), fill=dark)
        draw.rectangle((4, 5, 6, 8), fill=shade)
        draw.rectangle((9, 5, 11, 8), fill=shade)
        draw.rectangle((4, 13, 5, 15), fill=orange)
        draw.rectangle((9, 13, 10, 15), fill=orange)
    else:
        draw.rectangle((10, 5, 12, 9), fill=white)
        draw.rectangle((10, 3, 13, 6), fill=white)
        draw.rectangle((13, 4, 15, 5), fill=orange)
        draw.point((12, 4), fill=dark)
        if kind == "walk_2":
            draw.rectangle((6, 13, 6, 14), fill=orange)
            draw.rectangle((10, 13, 10, 14), fill=orange)
        else:
            draw.rectangle((5, 13, 5, 14), fill=orange)
            draw.rectangle((9, 13, 9, 14), fill=orange)

    return image.resize((48, 48), Image.NEAREST)


def generate_app_icon(path):
    if os.path.exists(path):
        return
    size = 256
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(
        (10, 10, size - 10, size - 10),
        radius=54,
        fill="#141417",
        outline="#45454E",
        width=4,
    )
    draw.ellipse((size - 84, 40, size - 58, 66), fill="#FFFFFF")

    font = None
    for name in ("segoeuib.ttf", "arialbd.ttf", "tahomabd.ttf"):
        try:
            font = ImageFont.truetype(name, 118)
            break
        except Exception:
            continue
    if font is None:
        font = _label_font(110)

    if font is not None:
        bbox = draw.textbbox((0, 0), "NS", font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        draw.text(
            ((size - text_w) / 2 - bbox[0], (size - text_h) / 2 - bbox[1]),
            "NS",
            font=font,
            fill="#FFFFFF",
        )

    image.save(
        path,
        format="ICO",
        sizes=[(16, 16), (32, 32), (64, 64), (256, 256)],
    )


def enable_dpi_awareness():
    """Enable per-monitor DPI awareness before the first HWND is created."""
    try:
        shcore = ctypes.WinDLL("shcore", use_last_error=True)
        shcore.SetProcessDpiAwareness.argtypes = [ctypes.c_int]
        shcore.SetProcessDpiAwareness.restype = ctypes.c_long
        result = int(shcore.SetProcessDpiAwareness(2))
        if result == 0:
            return True
        if result == -2147024891:  # E_ACCESSDENIED: already aware
            return True
    except Exception:
        pass
    try:
        set_legacy = user32.SetProcessDPIAware
        set_legacy.argtypes = []
        set_legacy.restype = wintypes.BOOL
        return bool(set_legacy())
    except Exception:
        return False


def format_geometry(width, height, x, y):
    """Build a Tk geometry string. Tk treats a plain '-x' as an offset from
    the right edge; the '+-x' form keeps a literal negative origin."""
    return "{}x{}+{}+{}".format(int(width), int(height), int(x), int(y))


def get_virtual_screen():
    vx = int(user32.GetSystemMetrics(SM_XVIRTUALSCREEN))
    vy = int(user32.GetSystemMetrics(SM_YVIRTUALSCREEN))
    vw = int(user32.GetSystemMetrics(SM_CXVIRTUALSCREEN))
    vh = int(user32.GetSystemMetrics(SM_CYVIRTUALSCREEN))
    if vw <= 0 or vh <= 0:
        vx = 0
        vy = 0
        vw = int(user32.GetSystemMetrics(SM_CXSCREEN)) or 1920
        vh = int(user32.GetSystemMetrics(SM_CYSCREEN)) or 1080
    return vx, vy, vw, vh


def get_work_area():
    rect = wintypes.RECT()
    try:
        ok = user32.SystemParametersInfoW(
            SPI_GETWORKAREA, 0, ctypes.byref(rect), 0
        )
        if ok and rect.right > rect.left and rect.bottom > rect.top:
            return rect
    except Exception:
        pass
    width = int(user32.GetSystemMetrics(SM_CXSCREEN)) or 1920
    height = int(user32.GetSystemMetrics(SM_CYSCREEN)) or 1080
    return wintypes.RECT(0, 0, width, height)


def _children(parent):
    out = []
    try:
        hwnd = win32gui.GetWindow(parent, win32con.GW_CHILD)
    except Exception:
        return out
    guard = 0
    while hwnd and guard < 128:
        out.append(hwnd)
        try:
            hwnd = win32gui.GetWindow(hwnd, win32con.GW_HWNDNEXT)
        except Exception:
            break
        guard += 1
    return out


def _listview_in(parent):
    try:
        defview = win32gui.FindWindowEx(parent, 0, "SHELLDLL_DefView", None)
    except Exception:
        return 0
    if not defview:
        return 0
    try:
        listview = win32gui.FindWindowEx(defview, 0, "SysListView32", "FolderView")
    except Exception:
        return 0
    return listview or 0


def find_desktop_listview():
    candidates = []
    try:
        progman = win32gui.FindWindow("Progman", None)
    except Exception:
        progman = 0
    if progman:
        candidates.append(progman)

    top_level = []

    def _enum(hwnd, _):
        top_level.append(hwnd)
        return True

    try:
        win32gui.EnumWindows(_enum, None)
    except Exception:
        pass

    for hwnd in top_level:
        try:
            if win32gui.GetClassName(hwnd) == "WorkerW":
                candidates.append(hwnd)
        except Exception:
            continue

    for parent in candidates:
        found = _listview_in(parent)
        if found:
            return found
        for child in _children(parent):
            found = _listview_in(child)
            if found:
                return found
    return 0


class IconEngine:
    FRAME_INTERVAL = 0.012
    RESYNC_INTERVAL = 3.0

    def __init__(self):
        self._lock = threading.RLock()
        self._hwnd = 0
        self._hproc = None
        self._remote = None
        self._count = 0
        self._saved = {}
        self._cache = {}
        self._enabled = False
        self._radius = 150
        self._speed = 24
        self._vel = {}
        self._last_sent = {}
        self._bounds = None
        self._orig_ext_style = 0
        self._ext_style_saved = False
        self._snap_clients = set()
        self._saved_hwnd = 0
        self._timer_raised = False
        self._stop = threading.Event()
        self._worker = None
        self.last_error = None

    def start(self):
        if self._worker is None:
            try:
                winmm.timeBeginPeriod(1)
                self._timer_raised = True
            except Exception:
                self._timer_raised = False
            self._worker = threading.Thread(
                target=self._loop, name="nstools-icons", daemon=True
            )
            self._worker.start()

    def is_linked(self):
        return bool(self._hwnd) and bool(self._hproc)

    def is_enabled(self):
        return bool(self._enabled)

    def attach(self):
        with self._lock:
            if self._hwnd and self._hproc and user32.IsWindow(self._hwnd):
                return True
            self._release_locked()

            hwnd = find_desktop_listview()
            if not hwnd:
                self.last_error = "desktop listview not found"
                return False

            try:
                _, pid = win32process.GetWindowThreadProcessId(hwnd)
            except Exception as exc:
                self.last_error = str(exc)
                return False

            hproc = kernel32.OpenProcess(
                PROCESS_VM_OPERATION | PROCESS_VM_READ | PROCESS_VM_WRITE,
                False,
                pid,
            )
            if not hproc:
                self.last_error = "OpenProcess failed ({})".format(
                    ctypes.get_last_error()
                )
                return False

            remote = kernel32.VirtualAllocEx(
                hproc,
                None,
                ctypes.sizeof(wintypes.POINT),
                MEM_COMMIT | MEM_RESERVE,
                PAGE_READWRITE,
            )
            if not remote:
                kernel32.CloseHandle(hproc)
                self.last_error = "VirtualAllocEx failed ({})".format(
                    ctypes.get_last_error()
                )
                return False

            self._hwnd = hwnd
            self._hproc = hproc
            self._remote = remote
            if hwnd != self._saved_hwnd:
                self._saved = {}
                self._saved_hwnd = hwnd
                self._ext_style_saved = False
                self._orig_ext_style = 0
            self._count = self._query_count()
            self._vel = {}
            self._last_sent = {}
            self._bounds = self._compute_bounds()
            if self._snap_clients:
                self._snap_off_locked()
            self.last_error = None
            return True

    def _release_locked(self):
        if self._remote and self._hproc:
            kernel32.VirtualFreeEx(self._hproc, self._remote, 0, MEM_RELEASE)
        if self._hproc:
            kernel32.CloseHandle(self._hproc)
        self._remote = None
        self._hproc = None
        self._hwnd = 0
        self._count = 0
        self._cache = {}
        self._vel = {}
        self._last_sent = {}
        self._bounds = None
        self._orig_ext_style = 0
        self._ext_style_saved = False

    def _query_count(self):
        if not self._hwnd:
            return 0
        result = ctypes.c_size_t(0)
        ok = user32.SendMessageTimeoutW(
            self._hwnd,
            LVM_GETITEMCOUNT,
            0,
            0,
            SMTO_ABORTIFHUNG,
            ENGINE_TIMEOUT,
            ctypes.byref(result),
        )
        if not ok:
            return 0
        return int(result.value)

    def _get_pos(self, index):
        with self._lock:
            if not (self._hwnd and self._hproc and self._remote):
                return None
            result = ctypes.c_size_t(0)
            ok = user32.SendMessageTimeoutW(
                self._hwnd,
                LVM_GETITEMPOSITION,
                index,
                self._remote,
                SMTO_ABORTIFHUNG,
                ENGINE_TIMEOUT,
                ctypes.byref(result),
            )
            if not ok or not result.value:
                return None
            point = wintypes.POINT()
            read = ctypes.c_size_t(0)
            ok = kernel32.ReadProcessMemory(
                self._hproc,
                self._remote,
                ctypes.byref(point),
                ctypes.sizeof(point),
                ctypes.byref(read),
            )
            if not ok:
                return None
            return int(point.x), int(point.y)

    def _set_pos(self, index, x, y):
        if not self._hwnd:
            return
        xi = int(round(x))
        yi = int(round(y))
        packed = ((yi & 0xFFFF) << 16) | (xi & 0xFFFF)
        user32.PostMessageW(self._hwnd, LVM_SETITEMPOSITION, index, packed)

    def _read_ext_style(self):
        if not self._hwnd:
            return None
        result = ctypes.c_size_t(0)
        ok = user32.SendMessageTimeoutW(
            self._hwnd,
            LVM_GETEXTENDEDLISTVIEWSTYLE,
            0,
            0,
            SMTO_ABORTIFHUNG,
            ENGINE_TIMEOUT,
            ctypes.byref(result),
        )
        if not ok:
            return None
        return int(result.value)

    def _apply_snap_to_grid(self, enabled):
        if not self._hwnd:
            return
        mask = LVS_EX_SNAPTOGRID
        style = mask if enabled else 0
        result = ctypes.c_size_t(0)
        user32.SendMessageTimeoutW(
            self._hwnd,
            LVM_SETEXTENDEDLISTVIEWSTYLE,
            mask,
            style,
            SMTO_ABORTIFHUNG,
            ENGINE_TIMEOUT,
            ctypes.byref(result),
        )

    def _snap_off_locked(self):
        if not self._hwnd:
            return
        if not self._ext_style_saved:
            style = self._read_ext_style()
            if style is None:
                return
            self._orig_ext_style = style
            self._ext_style_saved = True
            needs_change = bool(style & LVS_EX_SNAPTOGRID)
        else:
            needs_change = True
        if needs_change:
            self._apply_snap_to_grid(False)

    def acquire_snap(self, client):
        """Disable 'snap to grid' until every client releases it."""
        with self._lock:
            self._snap_clients.add(client)
            self._snap_off_locked()

    def release_snap(self, client):
        with self._lock:
            self._snap_clients.discard(client)
            if self._snap_clients or not self._ext_style_saved:
                return
            was_on = bool(self._orig_ext_style & LVS_EX_SNAPTOGRID)
            self._ext_style_saved = False
            self._orig_ext_style = 0
        if was_on:
            self._apply_snap_to_grid(True)

    def release_all_snap(self):
        with self._lock:
            self._snap_clients.clear()
            if not self._ext_style_saved:
                return
            was_on = bool(self._orig_ext_style & LVS_EX_SNAPTOGRID)
            self._ext_style_saved = False
            self._orig_ext_style = 0
        if was_on:
            self._apply_snap_to_grid(True)

    def _disable_snap_to_grid(self):
        self.acquire_snap("runaway")

    def _restore_snap_to_grid(self):
        self.release_snap("runaway")

    def window_handle(self):
        with self._lock:
            return self._hwnd

    def get_radius(self):
        with self._lock:
            return self._radius

    def get_speed(self):
        with self._lock:
            return self._speed

    def item_text(self, index):
        with self._lock:
            if not (self._hwnd and self._hproc):
                return ""
            struct_size = ctypes.sizeof(LVITEMW)
            text_chars = 260
            total = struct_size + text_chars * 2
            remote = kernel32.VirtualAllocEx(
                self._hproc,
                None,
                total,
                MEM_COMMIT | MEM_RESERVE,
                PAGE_READWRITE,
            )
            if not remote:
                return ""
            try:
                item = LVITEMW()
                item.mask = LVIF_TEXT
                item.iItem = index
                item.iSubItem = 0
                item.pszText = ctypes.c_void_p(remote + struct_size)
                item.cchTextMax = text_chars
                written = ctypes.c_size_t(0)
                if not kernel32.WriteProcessMemory(
                    self._hproc,
                    ctypes.c_void_p(remote),
                    ctypes.byref(item),
                    struct_size,
                    ctypes.byref(written),
                ):
                    return ""
                result = ctypes.c_size_t(0)
                ok = user32.SendMessageTimeoutW(
                    self._hwnd,
                    LVM_GETITEMTEXTW,
                    index,
                    remote,
                    SMTO_ABORTIFHUNG,
            ENGINE_TIMEOUT,
                    ctypes.byref(result),
                )
                if not ok or not result.value:
                    return ""
                buf = ctypes.create_string_buffer(text_chars * 2)
                read = ctypes.c_size_t(0)
                if not kernel32.ReadProcessMemory(
                    self._hproc,
                    ctypes.c_void_p(remote + struct_size),
                    buf,
                    text_chars * 2,
                    ctypes.byref(read),
                ):
                    return ""
                raw = buf.raw.decode("utf-16-le", errors="ignore")
                return raw.split("\x00", 1)[0].strip()
            finally:
                kernel32.VirtualFreeEx(
                    self._hproc, ctypes.c_void_p(remote), 0, MEM_RELEASE
                )

    def item_spacing(self):
        with self._lock:
            if not self._hwnd:
                return 75, 82
            result = ctypes.c_size_t(0)
            ok = user32.SendMessageTimeoutW(
                self._hwnd,
                LVM_GETITEMSPACING,
                0,
                0,
                SMTO_ABORTIFHUNG,
                ENGINE_TIMEOUT,
                ctypes.byref(result),
            )
            if not ok:
                return 75, 82
            value = int(result.value)
            cx = value & 0xFFFF
            cy = (value >> 16) & 0xFFFF
            if cx <= 0 or cy <= 0:
                return 75, 82
            return cx, cy

    def suspend(self):
        with self._lock:
            self._enabled = False

    def set_icons_visible(self, visible):
        with self._lock:
            if self._hwnd:
                user32.ShowWindow(self._hwnd, SW_SHOW if visible else SW_HIDE)

    def _compute_bounds(self):
        vx, vy, vw, vh = get_virtual_screen()
        if not self._hwnd:
            return 4.0, 4.0, float(vw) - EDGE_MARGIN, float(vh) - EDGE_MARGIN
        top_left = wintypes.POINT(vx, vy)
        bottom_right = wintypes.POINT(vx + vw, vy + vh)
        fallback = (
            4.0,
            4.0,
            float(vw) - EDGE_MARGIN,
            float(vh) - EDGE_MARGIN,
        )
        if not user32.ScreenToClient(self._hwnd, ctypes.byref(top_left)):
            return fallback
        if not user32.ScreenToClient(self._hwnd, ctypes.byref(bottom_right)):
            return fallback
        client = wintypes.RECT()
        if not user32.GetClientRect(self._hwnd, ctypes.byref(client)):
            return fallback
        min_x = max(float(top_left.x), 0.0) + 4.0
        min_y = max(float(top_left.y), 0.0) + 4.0
        max_x = (
            min(float(bottom_right.x), float(client.right)) - EDGE_MARGIN
        )
        max_y = (
            min(float(bottom_right.y), float(client.bottom)) - EDGE_MARGIN
        )
        if max_x <= min_x or max_y <= min_y:
            return fallback
        return min_x, min_y, max_x, max_y

    def _read_positions(self):
        positions = {}
        count = self._query_count()
        if count <= 0:
            return positions, 0
        misses = 0
        for index in range(count):
            pos = self._get_pos(index)
            if pos is None:
                misses += 1
                if misses >= 3:
                    break
                continue
            misses = 0
            positions[index] = (float(pos[0]), float(pos[1]))
        return positions, count

    def _snapshot(self):
        positions, count = self._read_positions()
        self._count = count
        if not self._saved:
            self._saved = dict(positions)
        self._cache = dict(positions)
        self._vel = {}
        self._last_sent = {}
        self._bounds = self._compute_bounds()

    def capture_positions(self):
        with self._lock:
            if not (self._hwnd and self._hproc):
                return {}
            positions, count = self._read_positions()
            self._count = count
            self._bounds = self._compute_bounds()
            return positions

    def restore_positions(self, positions):
        if not positions:
            return
        with self._lock:
            self._cache = dict(positions)
            self._vel = {}
            self._last_sent = {}
        for index, (x, y) in positions.items():
            self._set_pos(index, x, y)

    def set_enabled(self, on):
        on = bool(on)
        if on:
            if not self.attach():
                return False
            self.acquire_snap("runaway")
            with self._lock:
                if not self._saved:
                    self._snapshot()
                self._enabled = True
            return True

        with self._lock:
            self._enabled = False
            saved = dict(self._saved)
            self._saved = {}
            self._vel = {}
            self._last_sent = {}
        if saved:
            self.restore_positions(saved)
        self.release_snap("runaway")
        return True

    def forget_saved(self):
        with self._lock:
            self._saved = {}
            self._vel = {}
            self._last_sent = {}

    def set_radius(self, value):
        with self._lock:
            self._radius = max(50, min(400, int(value)))

    def set_speed(self, value):
        with self._lock:
            self._speed = max(5, min(60, int(value)))

    def reset(self):
        with self._lock:
            saved = dict(self._saved)
            self._saved = {}
            self._vel = {}
            self._last_sent = {}
        if saved:
            self.restore_positions(saved)
        self.release_snap("runaway")

    def shutdown(self):
        self._stop.set()
        worker = self._worker
        if worker is not None and worker.is_alive():
            worker.join(timeout=3.0)
        worker_alive = worker is not None and worker.is_alive()
        if self._timer_raised:
            try:
                winmm.timeEndPeriod(1)
            except Exception:
                pass
            self._timer_raised = False
        with self._lock:
            self._enabled = False
            saved = dict(self._saved)
            self._saved = {}
            self._vel = {}
            self._last_sent = {}
        try:
            self.set_icons_visible(True)
        except Exception:
            pass
        for index, (x, y) in saved.items():
            self._set_pos(index, x, y)
        self.release_all_snap()
        if worker_alive:
            return
        with self._lock:
            self._release_locked()

    def _resync(self):
        count = self._query_count()
        with self._lock:
            known = set(self._cache.keys())
            structure_changed = (
                count != self._count
                or any(index >= count for index in known)
            )
        if structure_changed:
            if count <= 0:
                return
            fresh = {}
            for index in range(count):
                pos = self._get_pos(index)
                if pos is not None:
                    fresh[index] = (float(pos[0]), float(pos[1]))
            bounds = self._compute_bounds()
            with self._lock:
                self._count = count
                self._bounds = bounds
                self._cache = dict(fresh)
                self._vel = {}
                self._last_sent = {
                    index: (int(round(x)), int(round(y)))
                    for index, (x, y) in fresh.items()
                }
            return
        fresh = {}
        for index in range(count):
            if index in known:
                continue
            pos = self._get_pos(index)
            if pos is not None:
                fresh[index] = (float(pos[0]), float(pos[1]))
        bounds = self._compute_bounds()
        with self._lock:
            self._count = count
            self._bounds = bounds
            for index, pos in fresh.items():
                if index not in self._cache:
                    self._cache[index] = pos
                    self._last_sent[index] = (
                        int(round(pos[0])),
                        int(round(pos[1])),
                    )

    def _tick(self):
        if not self._hwnd:
            return
        cursor = wintypes.POINT()
        if not user32.GetCursorPos(ctypes.byref(cursor)):
            return
        if not user32.ScreenToClient(self._hwnd, ctypes.byref(cursor)):
            return
        mx = float(cursor.x)
        my = float(cursor.y)

        moves = []
        with self._lock:
            radius = self._radius
            speed = self._speed
            if radius <= 0 or speed <= 0:
                return
            radius_sq = radius * radius
            bounds = self._bounds or self._compute_bounds()
            self._bounds = bounds
            min_x, min_y, max_x, max_y = bounds
            force_scale = speed * 0.045

            for index in list(self._cache.keys()):
                x, y = self._cache[index]
                vx, vy = self._vel.get(index, (0.0, 0.0))

                dx = (x + ICON_CENTER) - mx
                dy = (y + ICON_CENTER) - my
                dist_sq = dx * dx + dy * dy
                if 1e-6 < dist_sq < radius_sq:
                    dist = math.sqrt(dist_sq)
                    force = force_scale * (1.0 - dist / radius)
                    if force > 0.0:
                        vx += dx / dist * force
                        vy += dy / dist * force

                if vx == 0.0 and vy == 0.0:
                    rx = int(round(x))
                    ry = int(round(y))
                    if self._last_sent.get(index) != (rx, ry):
                        self._last_sent[index] = (rx, ry)
                        moves.append((index, rx, ry))
                    continue

                vx *= FRICTION
                vy *= FRICTION
                x += vx
                y += vy

                if x < min_x:
                    x = min_x
                    vx = -vx * BOUNCE
                elif x > max_x:
                    x = max_x
                    vx = -vx * BOUNCE
                if y < min_y:
                    y = min_y
                    vy = -vy * BOUNCE
                elif y > max_y:
                    y = max_y
                    vy = -vy * BOUNCE

                if abs(vx) < 0.02:
                    vx = 0.0
                if abs(vy) < 0.02:
                    vy = 0.0

                self._cache[index] = (x, y)
                if vx == 0.0 and vy == 0.0:
                    self._vel.pop(index, None)
                else:
                    self._vel[index] = (vx, vy)

                rx = int(round(x))
                ry = int(round(y))
                if self._last_sent.get(index) != (rx, ry):
                    self._last_sent[index] = (rx, ry)
                    moves.append((index, rx, ry))

        for index, rx, ry in moves:
            packed = ((ry & 0xFFFF) << 16) | (rx & 0xFFFF)
            user32.PostMessageW(self._hwnd, LVM_SETITEMPOSITION, index, packed)

    def _loop(self):
        last_resync = 0.0
        while not self._stop.is_set():
            if self._enabled and self._hwnd:
                if not user32.IsWindow(self._hwnd):
                    with self._lock:
                        self._enabled = False
                        self._release_locked()
                    time.sleep(0.2)
                    continue
                now = time.monotonic()
                if now - last_resync >= self.RESYNC_INTERVAL:
                    try:
                        self._resync()
                    except Exception:
                        pass
                    last_resync = now
                try:
                    self._tick()
                except Exception:
                    pass
                time.sleep(self.FRAME_INTERVAL)
            else:
                time.sleep(0.05)


SPLASH_LINES = (
    ("[INIT]", "Booting NSTools v1.0 (No Sense Tools)...", "init"),
    ("[SYS]", "Hooking explorer.exe & desktop SysListView32...", "info"),
    ("[MEM]", "Allocating virtual memory buffers... OK", "ok"),
    ("[GFX]", "Verifying display driver & compositor hooks...", "info"),
    ("[PHYS]", "Loading 2D rigid-body & collision solver...", "load"),
    ("[GRAV]", "Calibrating artificial gravity constants...", "load"),
    ("[SHDR]", "Compiling gravity & vortex shaders...", "load"),
    ("[VOID]", "Initializing event horizon & singularity core...", "info"),
    ("[TRIP]", "Initializing Screen Trip photon matrix...", "warn"),
    ("[GOOSE]", "Calibrating pixel goose flock...", "info"),
    ("[WARN]", "Common sense module missing. Bypassing safety...", "warn"),
    ("[UI]", "Preparing minimalist dark workspace...", "info"),
    ("[OK]", "ALL SYSTEMS NOMINAL", "ready"),
)


def show_splash():
    root = tk.Tk()
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.configure(bg=SPLASH_BORDER)

    width, height = 660, 340
    work = get_work_area()
    work_w = max(1, work.right - work.left)
    work_h = max(1, work.bottom - work.top)
    try:
        scaling = float(root.tk.call("tk", "scaling"))
    except Exception:
        scaling = 96.0 / 72.0
    dpi_scale = max(1.0, scaling / (96.0 / 72.0))
    width = min(int(width * dpi_scale), max(240, work_w - 40))
    height = min(int(height * dpi_scale), max(180, work_h - 40))
    left = work.left + max(0, (work_w - width) // 2)
    top = work.top + max(0, (work_h - height) // 2)
    root.geometry(format_geometry(width, height, left, top))

    inner = tk.Frame(root, bg=SPLASH_BG)
    inner.pack(fill="both", expand=True, padx=1, pady=1)

    header = tk.Label(
        inner,
        text="NSTOOLS KERNEL BOOTLOADER // BUILD 2026.12",
        bg=SPLASH_BG,
        fg="#6E6E78",
        font=("Consolas", 9),
        anchor="w",
    )
    header.pack(fill="x", padx=18, pady=(12, 6))

    tk.Frame(inner, bg="#242428", height=1).pack(fill="x", padx=18)

    body = tk.Text(
        inner,
        bg=SPLASH_BG,
        fg="#B9B9C0",
        font=("Consolas", 10),
        bd=0,
        highlightthickness=0,
        padx=18,
        pady=12,
        wrap="none",
        cursor="arrow",
        insertwidth=0,
    )
    body.pack(fill="both", expand=True)
    body.configure(state="disabled")

    progress = tk.Label(
        inner,
        text="",
        bg=SPLASH_BG,
        fg="#8C9AAB",
        font=("Consolas", 9),
        anchor="w",
    )
    body.pack_forget()
    progress.pack_forget()
    progress.pack(side="bottom", fill="x", padx=18, pady=(0, 12))
    body.pack(fill="both", expand=True)

    body.tag_configure("init", foreground="#FFFFFF")
    body.tag_configure("info", foreground="#8C9AAB")
    body.tag_configure("ok", foreground="#7ED88F")
    body.tag_configure("load", foreground="#8C9AAB")
    body.tag_configure("warn", foreground="#E6C079")
    body.tag_configure("ready", foreground="#FFFFFF")
    body.tag_configure("body", foreground="#B9B9C0")
    body.tag_configure("cursor", foreground="#FFFFFF")

    tokens = []
    for prefix, message, tag in SPLASH_LINES:
        for char in "{:<8} ".format(prefix):
            tokens.append((char, tag))
        for char in message:
            tokens.append((char, "body"))
        tokens.append(("\n", "body"))

    state = {"index": 0, "cursor": False}
    total = max(1, len(tokens))

    def render_progress():
        done = state["index"] / total
        filled = int(done * 20)
        bar = "\u2588" * filled + "\u2591" * (20 - filled)
        progress.configure(
            text="[{}]  {:3d}%".format(bar, int(done * 100))
        )

    def step():
        body.configure(state="normal")
        if state["cursor"]:
            try:
                body.delete("end-2c", "end-1c")
            except Exception:
                pass
            state["cursor"] = False

        if state["index"] >= len(tokens):
            render_progress()
            body.configure(state="disabled")
            root.after(520, finish)
            return

        tag = tokens[state["index"]][1]
        chunk = ""
        while state["index"] < len(tokens) and len(chunk) < 3:
            char, char_tag = tokens[state["index"]]
            if char_tag != tag:
                break
            chunk += char
            state["index"] += 1

        body.insert("end-1c", chunk, tag)
        if state["index"] < len(tokens):
            body.insert("end-1c", "\u258c", "cursor")
            body.see("end")
            state["cursor"] = True
        body.configure(state="disabled")
        render_progress()
        root.after(12, step)

    def finish(*_args):
        if state.get("done"):
            return
        state["done"] = True
        try:
            root.destroy()
        except Exception:
            pass

    for sequence in ("<Button-1>", "<Escape>", "<space>"):
        try:
            root.bind(sequence, finish)
        except Exception:
            pass
    try:
        root.after(9000, finish)
    except Exception:
        pass
    root.after(150, step)
    root.mainloop()


class PhysicsOverlay:
    ROTATION_STEP = 3.0
    ROTATION_BUCKETS = 120
    CACHE_LIMIT = 36
    COLLISION_RADIUS = 48.0

    def __init__(self, app, engine, on_abort=None):
        self.app = app
        self.engine = engine
        self.on_abort = on_abort
        self.win = None
        self.canvas = None
        self.bodies = []
        self.running = False
        self.starting = False
        self.gravity = 1.0
        self.bounciness = 0.6
        self.pull = 2.0
        self.swirl = 1.0
        self.mode = None
        self.margin = 90
        self._after_id = None
        self._last_time = 0.0
        self._saved = {}
        self._screen_w = 0
        self._screen_h = 0
        self._virtual_x = 0
        self._virtual_y = 0
        self._work_left = 0.0
        self._work_top = 0.0
        self._work_right = 0.0
        self._work_bottom = 0.0
        self._photos = []
        self._disc = []
        self._hole_center = (0.0, 0.0)
        self.snake_speed = 6.0
        self.turn_chaos = 0.5
        self._snake_heading = 0.0
        self._turn_target = 0.0
        self._next_turn = 0.0
        self.dragging = False
        self._drag_allowed = False
        self._lmb_prev = False
        self._hole_core = None
        self._hole_ring = None
        self._hole_outer = None
        self._ring_radius = 41.0
        self.geese_on = False
        self.geese = []
        self.geese_target_count = 6
        self.geese_speed = 3.0
        self._goose_frames = None
        self._goose_cache = {}
        self._dragged_goose = None
        self._goose_dragging = False
        self._lmb_prev_goose = False
        self._press_owned_by_goose = False
        self._mouse_pos = (0.0, 0.0)
        self._next_quack = 0.0
        self.trip_on = False
        self.trip_speed = 5.0
        self.trip_target_clones = 30
        self.trip_phase = 0.0
        self.trip_color_win = None
        self.trip_color_canvas = None
        self.trip_win = None
        self.trip_canvas = None
        self.trip_clones = []
        self._trip_sprites = []
        self._trip_photos = {}
        self.break_on = False
        self.break_size = 130
        self.break_shards_count = 12
        self.break_strikes = []
        self.break_pieces = []
        self._break_lmb_prev = False
        self._last_metrics = 0.0
        self._shutting_down = False
        self._app_topmost = False
        self._sound_lock = threading.Lock()
        self._goose_half = 24.0
        self.last_error = None

    def is_active(self):
        return self.mode is not None or self.starting

    def current_mode(self):
        return self.mode if self.is_active() else None

    def set_gravity(self, value):
        self.gravity = max(0.2, min(2.5, float(value)))

    def set_bounciness(self, value):
        self.bounciness = max(0.2, min(0.9, float(value)))

    def set_pull(self, value):
        self.pull = max(0.5, min(4.0, float(value)))

    def set_swirl(self, value):
        self.swirl = max(0.2, min(3.0, float(value)))

    def set_snake_speed(self, value):
        self.snake_speed = max(2.0, min(12.0, float(value)))

    def set_turn_chaos(self, value):
        self.turn_chaos = max(0.1, min(1.0, float(value)))

    def set_geese_count(self, value):
        count = max(1, min(20, int(round(float(value)))))
        self.geese_target_count = count
        if not self.geese_on or self.canvas is None:
            return
        while len(self.geese) > count:
            goose = self.geese.pop()
            try:
                self.canvas.delete(goose["item"])
            except Exception:
                pass
        while len(self.geese) < count:
            self._add_goose()

    def set_walk_speed(self, value):
        self.geese_speed = max(1.0, min(6.0, float(value)))

    def set_trip_speed(self, value):
        self.trip_speed = max(1.0, min(10.0, float(value)))

    def set_trip_count(self, value):
        count = max(10, min(60, int(round(float(value)))))
        self.trip_target_clones = count
        if not self.trip_on or self.trip_canvas is None:
            return
        while len(self.trip_clones) > count:
            clone = self.trip_clones.pop()
            try:
                self.trip_canvas.delete(clone["item"])
            except Exception:
                pass
        while len(self.trip_clones) < count:
            self._add_trip_clone()

    def set_break_size(self, value):
        self.break_size = max(60, min(250, int(round(float(value)))))

    def set_break_shards(self, value):
        self.break_shards_count = max(4, min(25, int(round(float(value)))))

    def start(self, mode="gravity"):
        if self.mode is not None or self.starting:
            return True
        if not self.engine.attach():
            return False
        self.mode = mode
        if mode == "snake":
            self._snake_heading = random.uniform(0.0, math.tau)
            self._turn_target = self._snake_heading
            self._next_turn = 0.0
        self.starting = True
        self.engine.suspend()
        try:
            self._refresh_metrics()
            try:
                self._lmb_prev = bool(
                    user32.GetAsyncKeyState(0x01) & 0x8000
                )
                self._lmb_prev_goose = self._lmb_prev
            except Exception:
                self._lmb_prev = False
                self._lmb_prev_goose = False
            self._saved = self.engine.capture_positions()
            if not self._saved:
                raise RuntimeError("no icon positions")
            self.engine.acquire_snap("physics")
            self._build_bodies()
            if not self.bodies:
                raise RuntimeError("no icon bodies")
            self.engine.set_icons_visible(False)
            self._show_overlay()
            if self.geese_on:
                self._spawn_geese()
        except Exception:
            self._abort()
            return False
        self.starting = False
        self._ensure_loop()
        return True

    def _ensure_loop(self):
        if self._shutting_down or self._after_id is not None:
            return
        try:
            self.running = True
            self._last_time = time.perf_counter()
            self._after_id = self.app.after(16, self._tick)
        except Exception:
            self._after_id = None
            self.running = False

    def _abort(self):
        self.starting = False
        self.mode = None
        try:
            self.engine.set_icons_visible(True)
        except Exception:
            pass
        saved = self._saved
        self._saved = {}
        if saved:
            try:
                self.engine.restore_positions(saved)
            except Exception:
                pass
        try:
            self.engine.release_snap("physics")
        except Exception:
            pass
        geese = self.geese_on
        if self.canvas is not None:
            for body in self.bodies:
                item = body.get("item")
                if item is not None:
                    try:
                        self.canvas.delete(item)
                    except Exception:
                        pass
            for item in (self._hole_core, self._hole_ring, self._hole_outer):
                if item is not None:
                    try:
                        self.canvas.delete(item)
                    except Exception:
                        pass
            for dot in self._disc:
                try:
                    self.canvas.delete(dot["item"])
                except Exception:
                    pass
        self.bodies = []
        self._disc = []
        self._photos = []
        self._hole_core = None
        self._hole_ring = None
        self._hole_outer = None
        if (
            self.win is not None
            and not geese
            and not self.trip_on
            and not self.break_on
        ):
            self._shutdown()
        if geese:
            try:
                self._ensure_window()
                self._ensure_goose_frames()
                self._spawn_geese()
                self._ensure_loop()
            except Exception:
                pass
        if self.on_abort is not None:
            try:
                self.on_abort()
            except Exception:
                pass

    def _desktop_folders(self):
        folders = []
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Explorer"
                r"\User Shell Folders",
            )
            try:
                value, _kind = winreg.QueryValueEx(key, "Desktop")
            finally:
                winreg.CloseKey(key)
            path = os.path.expandvars(str(value))
            if os.path.isdir(path):
                folders.append(path)
        except Exception:
            pass

        home = os.path.expanduser("~")
        for fallback in (
            os.path.join(home, "Desktop"),
            os.path.join(home, "OneDrive", "Desktop"),
        ):
            if os.path.isdir(fallback) and fallback not in folders:
                folders.append(fallback)

        public = os.environ.get("PUBLIC")
        if public:
            public_desktop = os.path.join(public, "Desktop")
            if os.path.isdir(public_desktop):
                folders.append(public_desktop)

        return folders

    def _desktop_names(self):
        mapping = {}
        for folder in self._desktop_folders():
            try:
                entries = os.listdir(folder)
            except Exception:
                continue
            for name in entries:
                path = os.path.join(folder, name)
                full = name.strip().lower()
                stem = os.path.splitext(name)[0].strip().lower()
                if full:
                    mapping.setdefault(full, path)
                if stem:
                    mapping.setdefault(stem, path)
        return mapping

    def _build_bodies(self):
        self.bodies = []
        hwnd = self.engine.window_handle()
        if not hwnd:
            return
        cell_w, cell_h = self.engine.item_spacing()
        scale = max(0.9, min(2.0, float(cell_w) / 75.0))
        names = self._desktop_names()
        icon_cache = {}
        vx = float(self._virtual_x)
        vy = float(self._virtual_y)
        vw = float(self._screen_w)
        vh = float(self._screen_h)

        for index, (x, y) in self._saved.items():
            try:
                gx, gy = win32gui.ClientToScreen(hwnd, (int(x), int(y)))
            except Exception:
                continue
            if gx < vx or gy < vy or gx >= vx + vw or gy >= vy + vh:
                continue

            try:
                label = self.engine.item_text(index)
            except Exception:
                label = ""

            icon = None
            path = names.get(label.strip().lower()) if label else None
            if path:
                if path in icon_cache:
                    icon = icon_cache[path]
                else:
                    try:
                        icon = extract_file_icon_hd(path)
                    except Exception:
                        icon = None
                    icon_cache[path] = icon

            sprite = build_icon_sprite(icon, label, scale)
            bbox = sprite.getbbox()
            if bbox:
                sprite = sprite.crop(bbox)
            half_w = max(12.0, sprite.size[0] / 2.0)
            half_h = max(12.0, sprite.size[1] / 2.0)
            self.bodies.append(
                {
                    "x": (gx - vx) + cell_w / 2.0,
                    "y": (gy - vy) + cell_h / 2.0,
                    "vx": random.uniform(-0.4, 0.4),
                    "vy": 0.0,
                    "angle": 0.0,
                    "omega": random.uniform(-0.5, 0.5),
                    "sprite": sprite,
                    "r": max(28.0, min(80.0, self.COLLISION_RADIUS * scale)),
                    "half_w": half_w,
                    "half_h": half_h,
                    "item": None,
                    "cache": {},
                    "order": [],
                }
            )

    def _floor_y(self):
        if self._work_bottom > self._work_top:
            return self._work_bottom
        return float(self._screen_h)

    def _refresh_metrics(self):
        vx, vy, vw, vh = get_virtual_screen()
        self._virtual_x = vx
        self._virtual_y = vy
        self._screen_w = vw
        self._screen_h = vh
        work = get_work_area()
        self._work_left = float(work.left - vx)
        self._work_top = float(work.top - vy)
        self._work_right = float(work.right - vx)
        self._work_bottom = float(work.bottom - vy)
        if self._work_right <= self._work_left:
            self._work_left = 0.0
            self._work_right = float(vw)
        if self._work_bottom <= self._work_top:
            self._work_top = 0.0
            self._work_bottom = float(vh)
        self._last_metrics = time.monotonic()
        if self.win is not None:
            try:
                self.win.geometry(format_geometry(vw, vh, vx, vy))
            except Exception:
                pass
        for window_name in ("trip_color_win", "trip_win"):
            window = getattr(self, window_name)
            if window is not None:
                try:
                    window.geometry(format_geometry(vw, vh, vx, vy))
                except Exception:
                    pass

    def _ensure_window(self):
        self._shutting_down = False
        if self.win is not None:
            return
        self._refresh_metrics()
        self.win = tk.Toplevel(self.app)
        self.win.overrideredirect(True)
        self.win.geometry(
            format_geometry(
                self._screen_w,
                self._screen_h,
                self._virtual_x,
                self._virtual_y,
            )
        )
        try:
            self.win.attributes("-topmost", True)
        except Exception:
            pass
        try:
            self.win.wm_attributes("-transparentcolor", KEY_HEX)
        except Exception:
            pass

        self.canvas = tk.Canvas(
            self.win, bg=KEY_HEX, highlightthickness=0, bd=0
        )
        self.canvas.pack(fill="both", expand=True)
        self._raise_app()
        try:
            self.app.after(150, self._raise_app)
            self.app.after(450, self._raise_app)
        except Exception:
            pass

    def _show_overlay(self):
        self._shutting_down = False
        self._ensure_window()
        self._refresh_metrics()

        self._photos = []
        for body in self.bodies:
            photo = self._sprite(body, 0)
            self._photos.append(photo)
            body["item"] = self.canvas.create_image(
                body["x"], body["y"], image=photo, anchor="center"
            )

        if self.mode == "blackhole":
            self._build_blackhole()

        if self.canvas is not None:
            self.canvas.tag_raise("breakfx")

        self._raise_app()

    def _set_app_topmost(self, on):
        on = bool(on)
        try:
            self.app.attributes("-topmost", on)
        except Exception:
            pass
        self._app_topmost = on

    def _raise_app(self):
        if (
            self.win is None
            and self.trip_win is None
            and self.trip_color_win is None
        ):
            return
        if not self._app_topmost:
            self._set_app_topmost(True)
        try:
            self.app.lift()
        except Exception:
            pass
        try:
            hwnd = int(self.app.wm_frame(), 16)
            user32.SetWindowPos(
                hwnd,
                wintypes.HWND(-1),
                0,
                0,
                0,
                0,
                0x0001 | 0x0002 | 0x0010 | 0x0200,
            )
        except Exception:
            pass

    def _build_blackhole(self):
        try:
            app_right = (
                self.app.winfo_rootx()
                + self.app.winfo_width()
                - self._virtual_x
            )
        except Exception:
            app_right = self._screen_w * 0.75
        app_right = max(0.0, min(float(app_right), float(self._screen_w)))
        cx = (app_right + self._screen_w) / 2.0
        cx = max(app_right + 90.0, min(cx, self._screen_w - 90.0))
        if self._work_bottom > self._work_top:
            cy = (self._work_top + self._work_bottom) / 2.0
        else:
            cy = self._screen_h / 2.0
        self._hole_center = (cx, cy)
        self._ring_radius = 41.0
        self._hole_core = self.canvas.create_oval(
            cx - 33, cy - 33, cx + 33, cy + 33, fill="#000000", outline=""
        )
        self._hole_ring = self.canvas.create_oval(
            cx - 41, cy - 41, cx + 41, cy + 41, outline="#FFFFFF", width=1
        )
        self._hole_outer = self.canvas.create_oval(
            cx - 49, cy - 49, cx + 49, cy + 49, outline="#3A3A40", width=1
        )
        self._disc = []
        for _ in range(28):
            angle = random.uniform(0.0, math.tau)
            radius = random.uniform(56.0, 150.0)
            size = random.uniform(1.0, 2.6)
            speed = random.uniform(0.5, 1.6) * (70.0 / radius)
            color = random.choice(("#FFFFFF", "#C9C9D2", "#8A8A95", "#55555E"))
            item = self.canvas.create_oval(0, 0, 0, 0, fill=color, outline="")
            self._disc.append(
                {
                    "item": item,
                    "angle": angle,
                    "radius": radius,
                    "speed": speed,
                    "size": size,
                }
            )

    def _update_disc(self, k):
        cx, cy = self._hole_center
        for dot in self._disc:
            dot["angle"] += dot["speed"] * 0.02 * k
            radius = dot["radius"]
            x = cx + math.cos(dot["angle"]) * radius
            y = cy + math.sin(dot["angle"]) * radius * 0.55
            size = dot["size"]
            self.canvas.coords(
                dot["item"], x - size, y - size, x + size, y + size
            )

    def _sprite(self, body, bucket):
        cache = body["cache"]
        photo = cache.get(bucket)
        if photo is not None:
            return photo
        rotated = body["sprite"].rotate(
            -bucket * self.ROTATION_STEP,
            resample=Image.NEAREST,
            expand=True,
        )
        mask = rotated.split()[3].point(
            lambda alpha: 255 if alpha > 110 else 0
        )
        background = Image.new("RGB", rotated.size, KEY_RGB)
        background.paste(rotated, mask=mask)
        photo = ImageTk.PhotoImage(background)
        cache[bucket] = photo
        body["order"].append(bucket)
        if len(body["order"]) > self.CACHE_LIMIT:
            old = body["order"].pop(0)
            if old != bucket:
                cache.pop(old, None)
        return photo

    def _tick(self):
        self._after_id = None
        if not self.running or self._shutting_down:
            return
        if (
            self.mode is None
            and not self.geese_on
            and not self.trip_on
            and not self.break_on
        ):
            self._shutdown()
            return
        now = time.perf_counter()
        dt = now - self._last_time
        if dt < 0.0:
            dt = 0.0
        if dt > 0.05:
            dt = 0.05
        self._last_time = now
        k = dt * 60.0

        if now - self._last_metrics >= 2.0:
            try:
                self._refresh_metrics()
            except Exception:
                pass

        try:
            if self.geese_on:
                self._update_goose_drag()
            if self.break_on:
                self._update_break_clicks()
            if self.mode is not None:
                self._step(k)
                self._draw(k)
            if self.geese_on:
                self._update_geese(k, dt)
            if self.trip_on:
                self._update_trip(k)
            if self.break_on:
                self._update_break_pieces(k)
        except Exception:
            self.last_error = traceback.format_exc()
            self.stop(restore=True)
            if self.on_abort is not None:
                try:
                    self.on_abort()
                except Exception:
                    pass
            return

        if (
            self.mode is not None
            or self.geese_on
            or self.trip_on
            or self.break_on
        ):
            self._ensure_loop()
        else:
            self._shutdown()

    def _step(self, k):
        if self.mode == "blackhole":
            self._update_drag(k)
            self._step_blackhole(k)
        elif self.mode == "snake":
            self._step_snake(k)
            return
        else:
            self._step_gravity(k)
        self._apply_cursor(k)
        self._resolve_collisions()
        self._clamp_speeds()

    @staticmethod
    def _approach_angle(current, target, factor):
        diff = (target - current + 180.0) % 360.0 - 180.0
        return current + diff * min(1.0, factor)

    def _cursor_in_app(self, mx, my):
        try:
            hwnd = int(self.app.wm_frame(), 16)
            rect = wintypes.RECT()
            if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
                return False
            return (
                rect.left <= mx <= rect.right
                and rect.top <= my <= rect.bottom
            )
        except Exception:
            return False

    def _hole_items_ready(self):
        return (
            self.canvas is not None
            and self._hole_core is not None
            and self._hole_ring is not None
            and self._hole_outer is not None
        )

    def _update_drag(self, k):
        if not self._hole_items_ready():
            return
        try:
            pressed = bool(user32.GetAsyncKeyState(0x01) & 0x8000)
            gx, gy = win32api.GetCursorPos()
        except Exception:
            return
        mx = float(gx) - self._virtual_x
        my = float(gy) - self._virtual_y

        if pressed and not self._lmb_prev:
            cx, cy = self._hole_center
            near = math.hypot(mx - cx, my - cy) <= 55.0
            self._drag_allowed = (
                near
                and not self._press_owned_by_goose
                and not self._cursor_in_app(gx, gy)
            )
        elif not pressed:
            self._drag_allowed = False
        self._lmb_prev = pressed
        self.dragging = pressed and self._drag_allowed

        if self.dragging:
            cx, cy = self._hole_center
            factor = min(1.0, 0.35 * k)
            self._hole_center = (
                cx + (mx - cx) * factor,
                cy + (my - cy) * factor,
            )

        target_radius = 48.0 if self.dragging else 41.0
        self._ring_radius += (target_radius - self._ring_radius) * min(
            1.0, 0.3 * k
        )
        cx, cy = self._hole_center
        radius = self._ring_radius
        self.canvas.coords(
            self._hole_core, cx - 33, cy - 33, cx + 33, cy + 33
        )
        self.canvas.coords(
            self._hole_ring,
            cx - radius,
            cy - radius,
            cx + radius,
            cy + radius,
        )
        self.canvas.coords(
            self._hole_outer,
            cx - radius - 8,
            cy - radius - 8,
            cx + radius + 8,
            cy + radius + 8,
        )
        self.canvas.itemconfigure(
            self._hole_ring, width=2 if self.dragging else 1
        )
        self.canvas.itemconfigure(
            self._hole_outer,
            outline="#8A8A95" if self.dragging else "#3A3A40",
        )

    def _step_blackhole(self, k):
        cx, cy = self._hole_center
        if not (
            0.0 <= cx <= self._screen_w
            and 0.0 <= cy <= self._screen_h
        ):
            cx = self._screen_w / 2.0
            cy = (self._floor_y() + self._work_top) / 2.0
            self._hole_center = (cx, cy)
        pull = self.pull
        swirl = self.swirl
        bounce = 0.7
        right = self._screen_w
        bottom = self._floor_y()

        for body in self.bodies:
            dx = cx - body["x"]
            dy = cy - body["y"]
            dist = math.hypot(dx, dy)
            if dist < 30.0:
                if dist < 1e-3:
                    nx, ny = 0.0, -1.0
                else:
                    nx, ny = dx / dist, dy / dist
                tx, ty = -ny, nx
                power = 14.0 + pull * 6.0
                body["vx"] = tx * power + nx * 3.0
                body["vy"] = ty * power + ny * 3.0
                body["omega"] += random.uniform(-4.0, 4.0)
            else:
                force = pull * 55.0 / max(dist, 70.0) * k
                body["vx"] += dx / dist * force
                body["vy"] += dy / dist * force
                body["vx"] += (-dy / dist) * swirl * 0.5 * k
                body["vy"] += (dx / dist) * swirl * 0.5 * k
                body["omega"] += swirl * 0.04 * k

            body["vx"] *= 0.999
            body["vy"] *= 0.999
            body["x"] += body["vx"] * k
            body["y"] += body["vy"] * k
            body["angle"] += body["omega"] * k

            half_w = body.get("half_w", 48.0)
            half_h = body.get("half_h", 48.0)
            if body["x"] < half_w:
                body["x"] = half_w
                body["vx"] = abs(body["vx"]) * bounce
            elif body["x"] > right - half_w:
                body["x"] = right - half_w
                body["vx"] = -abs(body["vx"]) * bounce
            if body["y"] < half_h:
                body["y"] = half_h
                body["vy"] = abs(body["vy"]) * bounce
            elif body["y"] > bottom - half_h:
                body["y"] = bottom - half_h
                body["vy"] = -abs(body["vy"]) * bounce

    def _step_snake(self, k):
        bodies = self.bodies
        if not bodies:
            return
        head = bodies[0]
        width = self._screen_w
        margin = 70.0
        safe_left = margin
        safe_right = max(margin + 1.0, width - margin)
        safe_top = margin
        floor = self._floor_y()
        safe_bottom = max(safe_top + 1.0, floor - max(56.0, head.get("half_h", 56.0)))
        speed = self.snake_speed
        chaos = self.turn_chaos
        now = time.monotonic()

        look = 60.0
        ahead_x = head["x"] + math.cos(self._snake_heading) * look
        ahead_y = head["y"] + math.sin(self._snake_heading) * look

        edge = 80.0
        push_x = 0.0
        push_y = 0.0
        for probe_x, probe_y in (
            (head["x"], head["y"]),
            (ahead_x, ahead_y),
        ):
            if probe_x - safe_left < edge:
                push_x += edge - (probe_x - safe_left)
            if safe_right - probe_x < edge:
                push_x -= edge - (safe_right - probe_x)
            if probe_y - safe_top < edge:
                push_y += edge - (probe_y - safe_top)
            if safe_bottom - probe_y < edge:
                push_y -= edge - (safe_bottom - probe_y)

        if abs(push_x) > 0.1 or abs(push_y) > 0.1:
            desired = math.atan2(push_y, push_x)
            diff = (
                desired - self._snake_heading + math.pi
            ) % math.tau - math.pi
            self._snake_heading += diff * min(1.0, 0.22 * k)
            self._turn_target = self._snake_heading
            self._next_turn = now + 0.4
        else:
            if now >= self._next_turn:
                self._turn_target = self._snake_heading + random.uniform(
                    -1.2, 1.2
                ) * (0.4 + chaos)
                self._next_turn = now + random.uniform(0.4, 1.5) * (
                    1.3 - chaos
                )
            diff = (
                self._turn_target - self._snake_heading + math.pi
            ) % math.tau - math.pi
            self._snake_heading += diff * min(1.0, 0.06 * k)

        head["x"] += math.cos(self._snake_heading) * speed * k
        head["y"] += math.sin(self._snake_heading) * speed * k
        head["x"] = min(max(head["x"], safe_left), safe_right)
        head["y"] = min(max(head["y"], safe_top), safe_bottom)
        head["angle"] = self._approach_angle(
            head["angle"],
            math.degrees(self._snake_heading) + 90.0,
            0.2 * k,
        )

        spacing = 60.0
        for index in range(1, len(bodies)):
            prev = bodies[index - 1]
            cur = bodies[index]
            dx = prev["x"] - cur["x"]
            dy = prev["y"] - cur["y"]
            dist = math.hypot(dx, dy)
            if dist < 1e-3:
                continue
            target_x = prev["x"] - dx / dist * spacing
            target_y = prev["y"] - dy / dist * spacing
            pull = min(1.0, 0.35 * k)
            cur["x"] += (target_x - cur["x"]) * pull
            cur["y"] += (target_y - cur["y"]) * pull
            cur["x"] = max(safe_left, min(safe_right, cur["x"]))
            cur["y"] = max(safe_top, min(safe_bottom, cur["y"]))
            move_angle = math.atan2(dy, dx)
            cur["angle"] = self._approach_angle(
                cur["angle"],
                math.degrees(move_angle) + 90.0,
                0.18 * k,
            )

    def _step_gravity(self, k):
        floor = self._floor_y()
        right = self._screen_w
        accel = self.gravity * 0.6 * k
        bounce = self.bounciness
        bodies = self.bodies

        for body in bodies:
            body["vy"] += accel
            body["x"] += body["vx"] * k
            body["y"] += body["vy"] * k
            body["angle"] += body["omega"] * k

            half_w = body.get("half_w", 48.0)
            half_h = body.get("half_h", 48.0)
            if body["x"] < half_w:
                body["x"] = half_w
                body["vx"] = abs(body["vx"]) * bounce
                body["omega"] += body["vy"] * 0.01
            elif body["x"] > right - half_w:
                body["x"] = right - half_w
                body["vx"] = -abs(body["vx"]) * bounce
                body["omega"] -= body["vy"] * 0.01

            if body["y"] < half_h:
                body["y"] = half_h
                body["vy"] = abs(body["vy"]) * bounce

            if body["y"] > floor - half_h:
                body["y"] = floor - half_h
                if abs(body["vy"]) > 0.8:
                    body["vy"] = -abs(body["vy"]) * bounce
                else:
                    body["vy"] = 0.0
                body["vx"] *= 0.93
                body["omega"] = body["omega"] * 0.92 + body["vx"] * 0.03
                if abs(body["vx"]) < 0.02:
                    body["vx"] = 0.0
                if abs(body["omega"]) < 0.02:
                    body["omega"] = 0.0

    def _apply_cursor(self, k):
        if not self.app.runaway_active():
            return
        try:
            gx, gy = win32api.GetCursorPos()
            mx = float(gx) - self._virtual_x
            my = float(gy) - self._virtual_y
        except Exception:
            mx, my = -10000.0, -10000.0
        radius = float(self.engine.get_radius())
        speed = float(self.engine.get_speed())
        radius_sq = radius * radius
        for body in self.bodies:
            dx = body["x"] - mx
            dy = body["y"] - my
            dist_sq = dx * dx + dy * dy
            if 1e-3 < dist_sq < radius_sq:
                dist = math.sqrt(dist_sq)
                force = speed * 0.06 * (1.0 - dist / radius) * k
                body["vx"] += dx / dist * force
                body["vy"] += dy / dist * force
                body["omega"] += force * 0.04

    def _resolve_collisions(self):
        bodies = self.bodies
        bounce = self.bounciness
        count = len(bodies)
        for i in range(count):
            a = bodies[i]
            for j in range(i + 1, count):
                b = bodies[j]
                dx = b["x"] - a["x"]
                dy = b["y"] - a["y"]
                min_dist = a["r"] + b["r"]
                dist_sq = dx * dx + dy * dy
                if dist_sq >= min_dist * min_dist or dist_sq < 1e-6:
                    continue
                dist = math.sqrt(dist_sq)
                nx = dx / dist
                ny = dy / dist
                shift = (min_dist - dist) * 0.5
                a["x"] -= nx * shift
                a["y"] -= ny * shift
                b["x"] += nx * shift
                b["y"] += ny * shift

                rvx = b["vx"] - a["vx"]
                rvy = b["vy"] - a["vy"]
                vn = rvx * nx + rvy * ny
                if vn < 0.0:
                    imp = -(1.0 + bounce) * vn * 0.5
                    a["vx"] -= imp * nx
                    a["vy"] -= imp * ny
                    b["vx"] += imp * nx
                    b["vy"] += imp * ny
                    tx = -ny
                    ty = nx
                    vt = rvx * tx + rvy * ty
                    a["omega"] -= vt * 0.02
                    b["omega"] += vt * 0.02

    def _clamp_speeds(self):
        for body in self.bodies:
            speed_sq = body["vx"] * body["vx"] + body["vy"] * body["vy"]
            if speed_sq > 3600.0:
                scale = 60.0 / math.sqrt(speed_sq)
                body["vx"] *= scale
                body["vy"] *= scale
            if body["omega"] > 12.0:
                body["omega"] = 12.0
            elif body["omega"] < -12.0:
                body["omega"] = -12.0

    def _draw(self, k=1.0):
        if self.canvas is None:
            return
        for body in self.bodies:
            bucket = int(body["angle"] // self.ROTATION_STEP)
            bucket %= self.ROTATION_BUCKETS
            photo = self._sprite(body, bucket)
            self.canvas.coords(body["item"], body["x"], body["y"])
            self.canvas.itemconfigure(body["item"], image=photo)
        if self.mode == "blackhole":
            self._update_disc(k)

    def stop(self, restore=True):
        if self.mode is not None:
            self.stop_icons(restore=restore)
        if self.geese_on:
            self.stop_geese()
        if self.trip_on or self.trip_win is not None:
            self.stop_trip()
        if self.break_on or self.break_strikes or self.break_pieces:
            self.stop_break()
        if self.win is not None:
            self._shutdown()

    def stop_icons(self, restore=True):
        if self.mode is None:
            return
        self.mode = None
        if self.canvas is not None:
            for body in self.bodies:
                try:
                    self.canvas.delete(body["item"])
                except Exception:
                    pass
            for item in (self._hole_core, self._hole_ring, self._hole_outer):
                if item is not None:
                    try:
                        self.canvas.delete(item)
                    except Exception:
                        pass
            for dot in self._disc:
                try:
                    self.canvas.delete(dot["item"])
                except Exception:
                    pass
        for body in self.bodies:
            body["cache"].clear()
            body["order"].clear()
        self.bodies = []
        self._disc = []
        self.dragging = False
        self._drag_allowed = False
        self._lmb_prev = False
        self._hole_core = None
        self._hole_ring = None
        self._hole_outer = None
        try:
            self.engine.set_icons_visible(True)
        except Exception:
            pass
        saved = self._saved
        self._saved = {}
        if restore and saved:
            try:
                self.engine.restore_positions(saved)
            except Exception:
                pass
        try:
            self.engine.release_snap("physics")
        except Exception:
            pass
        self._photos = []
        if not self.geese_on and not self.trip_on and not self.break_on:
            self._shutdown()

    def stop_geese(self):
        if not self.geese_on:
            return
        self.geese_on = False
        if self.canvas is not None:
            for goose in self.geese:
                try:
                    self.canvas.delete(goose["item"])
                except Exception:
                    pass
        self.geese = []
        self._goose_cache = {}
        self._dragged_goose = None
        self._goose_dragging = False
        self._press_owned_by_goose = False
        if self.mode is None and not self.trip_on and not self.break_on:
            self._shutdown()

    def _shutdown(self):
        if self._shutting_down:
            return
        self._shutting_down = True
        if self._after_id is not None:
            try:
                self.app.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None
        if self._saved:
            saved = self._saved
            self._saved = {}
            try:
                self.engine.restore_positions(saved)
            except Exception:
                pass
        try:
            self.engine.release_snap("physics")
        except Exception:
            pass
        if self.canvas is not None:
            try:
                self.canvas.delete("all")
            except Exception:
                pass
        if self.win is not None:
            try:
                self.win.destroy()
            except Exception:
                pass
        self.win = None
        self.canvas = None
        self.bodies = []
        self.geese = []
        self._disc = []
        self._photos = []
        self._saved = {}
        self._goose_cache = {}
        self.dragging = False
        self._drag_allowed = False
        self._lmb_prev = False
        self._goose_dragging = False
        self._dragged_goose = None
        self._press_owned_by_goose = False
        for window_name in ("trip_win", "trip_color_win"):
            window = getattr(self, window_name)
            if window is not None:
                try:
                    window.destroy()
                except Exception:
                    pass
                setattr(self, window_name, None)
        self.trip_canvas = None
        self.trip_color_canvas = None
        self.trip_clones = []
        self._trip_sprites = []
        self._trip_photos = {}
        self.break_on = False
        self.break_strikes = []
        self.break_pieces = []
        self._break_lmb_prev = False
        self.trip_on = False
        self.running = False
        self.starting = False
        self._last_metrics = 0.0
        try:
            if self.app.state() == "iconic":
                self.app.deiconify()
        except Exception:
            pass
        try:
            self.engine.set_icons_visible(True)
        except Exception:
            pass
        self._set_app_topmost(False)
        self._shutting_down = False

    def start_geese(self):
        if self.geese_on:
            return True
        self.geese_on = True
        if self.starting:
            return True
        try:
            if self.win is None:
                self._ensure_window()
            self._spawn_geese()
        except Exception:
            self.geese_on = False
            if (
                self.win is not None
                and self.mode is None
                and not self.trip_on
                and not self.break_on
            ):
                self._shutdown()
            return False
        self._next_quack = time.monotonic() + random.uniform(6.0, 12.0)
        try:
            self._lmb_prev_goose = bool(
                user32.GetAsyncKeyState(0x01) & 0x8000
            )
        except Exception:
            self._lmb_prev_goose = False
        self._ensure_loop()
        return True

    def respawn_geese(self):
        if not self.geese_on or self.canvas is None:
            return
        self._spawn_geese()

    def _ensure_goose_frames(self):
        if self._goose_frames is not None:
            return
        self._goose_frames = {}
        cell_w, _cell_h = self.engine.item_spacing()
        scale = max(1.0, min(2.0, float(cell_w) / 75.0))
        size = max(32, int(round(48.0 * scale)))
        self._goose_half = size / 2.0
        for name in ("walk_1", "walk_2", "idle_look", "idle_peck", "drag_fall"):
            frame = _draw_goose_frame(name)
            if frame.size != (size, size):
                frame = frame.resize((size, size), Image.NEAREST)
            bbox = frame.getbbox()
            if bbox:
                frame = frame.crop(bbox)
            self._goose_frames[name] = frame

    def _goose_photo(self, frame, angle, flip):
        key = (frame, angle, flip)
        photo = self._goose_cache.get(key)
        if photo is not None:
            return photo
        sprite = self._goose_frames[frame]
        if flip:
            sprite = sprite.transpose(Image.FLIP_LEFT_RIGHT)
        bbox = sprite.getbbox()
        if bbox:
            sprite = sprite.crop(bbox)
        rotated = sprite.rotate(-angle, resample=Image.NEAREST, expand=True)
        mask = rotated.split()[3].point(
            lambda alpha: 255 if alpha > 110 else 0
        )
        background = Image.new("RGB", rotated.size, KEY_RGB)
        background.paste(rotated, mask=mask)
        photo = ImageTk.PhotoImage(background)
        self._goose_cache[key] = photo
        return photo

    def _spawn_geese(self):
        if self.canvas is None:
            return
        self._ensure_goose_frames()
        for goose in self.geese:
            try:
                self.canvas.delete(goose["item"])
            except Exception:
                pass
        self.geese = []
        self._dragged_goose = None
        self._goose_dragging = False
        self._press_owned_by_goose = False
        self._next_quack = time.monotonic() + random.uniform(6.0, 12.0)
        for _ in range(self.geese_target_count):
            self._add_goose()

    def _add_goose(self):
        self._ensure_goose_frames()
        half = self._goose_half
        floor_y = self._floor_y() - half
        top_y = half
        left_x = half
        right_x = max(left_x + 1.0, self._screen_w - half)
        surface = random.choice(("floor", "left", "top", "right"))
        if surface == "floor":
            x = random.uniform(left_x + 30.0, max(left_x + 31.0, right_x - 30.0))
            y = floor_y
        elif surface == "top":
            x = random.uniform(left_x + 30.0, max(left_x + 31.0, right_x - 30.0))
            y = top_y
        elif surface == "left":
            x = left_x
            y = random.uniform(top_y + 40.0, max(top_y + 41.0, floor_y - 30.0))
        else:
            x = right_x
            y = random.uniform(top_y + 40.0, max(top_y + 41.0, floor_y - 30.0))

        direction = random.choice((-1, 1))
        frame = "walk_1"
        angle = {"floor": 0, "left": 90, "top": 180, "right": 270}[
            surface
        ]
        photo = self._goose_photo(frame, angle, direction < 0)
        item = self.canvas.create_image(x, y, image=photo, anchor="center")
        self.geese.append(
            {
                "x": x,
                "y": y,
                "surface": surface,
                "dir": direction,
                "state": "walk",
                "idle_in": random.uniform(2.0, 5.0),
                "idle_left": 0.0,
                "idle_peck": False,
                "anim": 0.0,
                "walk_frame": 0,
                "frame": frame,
                "item": item,
                "falling": False,
                "vy": 0.0,
            }
        )

    def _nearest_goose(self, mx, my, radius):
        best = None
        best_dist = radius * radius
        for goose in self.geese:
            dx = goose["x"] - mx
            dy = goose["y"] - my
            dist_sq = dx * dx + dy * dy
            if dist_sq <= best_dist:
                best_dist = dist_sq
                best = goose
        return best

    def _update_goose_drag(self):
        if not self.geese:
            return
        try:
            pressed = bool(user32.GetAsyncKeyState(0x01) & 0x8000)
            gx, gy = win32api.GetCursorPos()
        except Exception:
            return
        mx = float(gx) - self._virtual_x
        my = float(gy) - self._virtual_y
        self._mouse_pos = (mx, my)

        if pressed and not self._lmb_prev_goose:
            self._press_owned_by_goose = False
            if not self._cursor_in_app(gx, gy):
                goose = self._nearest_goose(mx, my, 32.0)
                if goose is not None:
                    self._dragged_goose = goose
                    self._goose_dragging = True
                    self._press_owned_by_goose = True
                    goose["state"] = "walk"
                    goose["falling"] = False
        elif not pressed:
            if self._goose_dragging and self._dragged_goose is not None:
                goose = self._dragged_goose
                half = self._goose_half
                goose["x"] = min(
                    max(goose["x"], half),
                    max(half + 1.0, self._screen_w - half),
                )
                goose["y"] = min(
                    max(goose["y"], half),
                    max(half + 1.0, self._floor_y() - half),
                )
                goose["falling"] = True
                goose["vy"] = 2.0
            self._goose_dragging = False
            self._dragged_goose = None
            self._press_owned_by_goose = False

        self._lmb_prev_goose = pressed
        if self._goose_dragging and self._dragged_goose is not None:
            self._dragged_goose["x"] = mx
            self._dragged_goose["y"] = my

    def _update_geese(self, k, dt):
        if not self.geese:
            return
        now = time.monotonic()
        half = self._goose_half
        floor_y = self._floor_y() - half
        top_y = half
        left_x = half
        right_x = max(left_x + 1.0, self._screen_w - half)
        speed_base = self.geese_speed

        for goose in self.geese:
            if goose is self._dragged_goose and self._goose_dragging:
                goose["frame"] = "drag_fall"
                continue

            if goose["falling"]:
                goose["vy"] += 1.4 * k
                goose["y"] += goose["vy"] * k
                goose["frame"] = "drag_fall"
                goose["x"] = min(max(goose["x"], left_x), right_x)
                if goose["y"] >= floor_y:
                    goose["y"] = floor_y
                    goose["vy"] = 0.0
                    goose["falling"] = False
                    goose["surface"] = "floor"
                    goose["dir"] = random.choice((-1, 1))
                    goose["state"] = "walk"
                    goose["idle_in"] = random.uniform(2.0, 5.0)
                continue

            if goose["state"] == "idle":
                goose["idle_left"] -= dt
                goose["frame"] = (
                    "idle_peck" if goose["idle_peck"] else "idle_look"
                )
                if goose["idle_left"] <= 0.0:
                    goose["state"] = "walk"
                    goose["idle_in"] = random.uniform(2.0, 5.0)
                continue

            goose["idle_in"] -= dt
            if goose["idle_in"] <= 0.0:
                goose["state"] = "idle"
                goose["idle_left"] = random.uniform(1.5, 3.0)
                goose["idle_peck"] = random.random() < 0.5
                continue

            step = speed_base * 0.35 * k
            surface = goose["surface"]
            direction = goose["dir"]

            if surface == "floor":
                goose["x"] += direction * step
                if goose["x"] <= left_x:
                    if random.random() < 0.6:
                        goose["surface"] = "left"
                        goose["y"] = floor_y
                        goose["dir"] = -1
                    else:
                        goose["dir"] = 1
                    goose["x"] = left_x
                elif goose["x"] >= right_x:
                    if random.random() < 0.6:
                        goose["surface"] = "right"
                        goose["y"] = floor_y
                        goose["dir"] = -1
                    else:
                        goose["dir"] = -1
                    goose["x"] = right_x
            elif surface == "left":
                goose["y"] += direction * step
                if goose["y"] <= top_y:
                    if random.random() < 0.6:
                        goose["surface"] = "top"
                        goose["x"] = left_x
                        goose["dir"] = 1
                    else:
                        goose["dir"] = 1
                    goose["y"] = top_y
                elif goose["y"] >= floor_y:
                    if random.random() < 0.6:
                        goose["surface"] = "floor"
                        goose["x"] = left_x
                        goose["dir"] = 1
                    else:
                        goose["dir"] = -1
                    goose["y"] = floor_y
            elif surface == "top":
                goose["x"] += direction * step
                if goose["x"] <= left_x:
                    if random.random() < 0.6:
                        goose["surface"] = "left"
                        goose["y"] = top_y
                        goose["dir"] = 1
                    else:
                        goose["dir"] = 1
                    goose["x"] = left_x
                elif goose["x"] >= right_x:
                    if random.random() < 0.6:
                        goose["surface"] = "right"
                        goose["y"] = top_y
                        goose["dir"] = 1
                    else:
                        goose["dir"] = -1
                    goose["x"] = right_x
            else:
                goose["y"] += direction * step
                if goose["y"] <= top_y:
                    if random.random() < 0.6:
                        goose["surface"] = "top"
                        goose["x"] = right_x
                        goose["dir"] = -1
                    else:
                        goose["dir"] = 1
                    goose["y"] = top_y
                elif goose["y"] >= floor_y:
                    if random.random() < 0.6:
                        goose["surface"] = "floor"
                        goose["x"] = right_x
                        goose["dir"] = -1
                    else:
                        goose["dir"] = -1
                    goose["y"] = floor_y

            goose["anim"] += dt
            if goose["anim"] >= 0.22:
                goose["anim"] = 0.0
                goose["walk_frame"] = 1 - goose["walk_frame"]
            goose["frame"] = (
                "walk_1" if goose["walk_frame"] == 0 else "walk_2"
            )

        if now >= self._next_quack:
            self._next_quack = now + random.uniform(8.0, 18.0)
            if self.geese:
                self._quack()

        self._draw_geese()

    def _draw_geese(self):
        if self.canvas is None:
            return
        for goose in self.geese:
            angle = {"floor": 0, "left": 90, "top": 180, "right": 270}[
                goose["surface"]
            ]
            flip = goose["dir"] < 0
            photo = self._goose_photo(goose["frame"], angle, flip)
            self.canvas.coords(goose["item"], goose["x"], goose["y"])
            self.canvas.itemconfigure(goose["item"], image=photo)

    def _quack(self):
        def run():
            if winsound is None:
                return
            if not self._sound_lock.acquire(False):
                return
            try:
                winsound.Beep(520, 45)
                winsound.Beep(380, 65)
            except Exception:
                pass
            finally:
                self._sound_lock.release()

        try:
            threading.Thread(target=run, daemon=True).start()
        except Exception:
            pass

    def start_trip(self):
        if self.trip_on:
            return True
        self.trip_on = True
        self._shutting_down = False
        try:
            self._refresh_metrics()
            self._ensure_trip_windows()
            self._build_trip_sprites()
            self._spawn_trip_clones()
        except Exception:
            self.trip_on = False
            self.stop_trip()
            return False
        self.trip_phase = random.random()
        self._ensure_loop()
        return True

    def stop_trip(self):
        if (
            not self.trip_on
            and self.trip_win is None
            and self.trip_color_win is None
        ):
            return
        self.trip_on = False
        for window_name in ("trip_win", "trip_color_win"):
            window = getattr(self, window_name)
            if window is not None:
                try:
                    window.destroy()
                except Exception:
                    pass
                setattr(self, window_name, None)
        self.trip_canvas = None
        self.trip_color_canvas = None
        self.trip_clones = []
        self._trip_photos = {}
        self._trip_sprites = []
        if self.mode is None and not self.geese_on and not self.break_on:
            self._shutdown()

    def start_break(self):
        if self.break_on:
            return True
        try:
            self._ensure_window()
            if self.canvas is None:
                return False
        except Exception:
            if (
                self.win is not None
                and self.mode is None
                and not self.geese_on
                and not self.trip_on
            ):
                self._shutdown()
            return False
        self.break_on = True
        self._shutting_down = False
        try:
            self._break_lmb_prev = bool(
                user32.GetAsyncKeyState(0x01) & 0x8000
            )
        except Exception:
            self._break_lmb_prev = False
        self._raise_app()
        try:
            self.app.after(150, self._raise_app)
            self.app.after(450, self._raise_app)
        except Exception:
            pass
        self._ensure_loop()
        return True

    def stop_break(self):
        if (
            not self.break_on
            and not self.break_strikes
            and not self.break_pieces
        ):
            return
        self.break_on = False
        self._break_lmb_prev = False
        self._clear_break_items()
        if self.mode is None and not self.geese_on and not self.trip_on:
            self._shutdown()

    def clear_break(self):
        self._clear_break_items()

    def _clear_break_items(self):
        if self.canvas is not None:
            for strike in self.break_strikes:
                for item in strike["items"]:
                    try:
                        self.canvas.delete(item)
                    except Exception:
                        pass
            for piece in self.break_pieces:
                try:
                    self.canvas.delete(piece["item"])
                except Exception:
                    pass
        self.break_strikes = []
        self.break_pieces = []

    def _update_break_clicks(self):
        if self.canvas is None:
            return
        try:
            pressed = bool(user32.GetAsyncKeyState(0x01) & 0x8000)
            gx, gy = win32api.GetCursorPos()
        except Exception:
            return
        rising = pressed and not self._break_lmb_prev
        self._break_lmb_prev = pressed
        if not rising:
            return
        if self._cursor_in_app(gx, gy):
            return
        mx = float(gx) - self._virtual_x
        my = float(gy) - self._virtual_y
        screen_w = self._screen_w or 1920
        screen_h = self._screen_h or 1080
        if mx < 0.0 or my < 0.0 or mx > screen_w or my > screen_h:
            return
        self._spawn_break(mx, my)

    def _spawn_break(self, cx, cy):
        if self.canvas is None:
            return
        radius = float(self.break_size)
        ray_count = random.randint(7, 12)
        base = random.uniform(0.0, math.tau)
        rays = []
        items = []
        for index in range(ray_count):
            angle = base + math.tau * index / ray_count
            angle += random.uniform(-0.16, 0.16)
            points = [(cx, cy)]
            x, y = cx, cy
            length = radius * random.uniform(0.55, 1.15)
            segments = random.randint(3, 5)
            step = length / segments
            for _ in range(segments):
                angle += random.uniform(-0.22, 0.22)
                seg = step * random.uniform(0.75, 1.25)
                x += math.cos(angle) * seg
                y += math.sin(angle) * seg
                points.append((x, y))
            rays.append(points)
            parts = len(points) - 1
            for part in range(parts):
                x1, y1 = points[part]
                x2, y2 = points[part + 1]
                t = (part + 1.0) / parts
                if t < 0.34:
                    color = "#FFFFFF"
                    width = 2
                elif t < 0.68:
                    color = "#D0D0D8"
                    width = 1
                else:
                    color = "#9A9AA2"
                    width = 1
                items.append(
                    self.canvas.create_line(
                        x1,
                        y1,
                        x2,
                        y2,
                        fill=color,
                        width=width,
                        tags="breakfx",
                    )
                )
        ring_count = random.randint(2, 4)
        for ring in range(ring_count):
            frac = 0.24 + 0.58 * (ring + 1) / (ring_count + 1)
            for index in range(ray_count):
                ax, ay = self._point_on_polyline(rays[index], frac)
                bx, by = self._point_on_polyline(
                    rays[(index + 1) % ray_count], frac
                )
                mx = (ax + bx) / 2.0 + random.uniform(-5.0, 5.0)
                my = (ay + by) / 2.0 + random.uniform(-5.0, 5.0)
                color = "#D0D0D8" if frac < 0.55 else "#9A9AA2"
                items.append(
                    self.canvas.create_line(
                        ax,
                        ay,
                        mx,
                        my,
                        bx,
                        by,
                        fill=color,
                        width=1,
                        smooth=True,
                        tags="breakfx",
                    )
                )
        self.break_strikes.append({"items": items})
        while len(self.break_strikes) > 25:
            oldest = self.break_strikes.pop(0)
            for item in oldest["items"]:
                try:
                    self.canvas.delete(item)
                except Exception:
                    pass
        self._spawn_break_pieces(cx, cy)
        self._break_sound()
        self._break_impulse(cx, cy)

    @staticmethod
    def _point_on_polyline(points, fraction):
        if len(points) < 2:
            return points[0]
        lengths = []
        total = 0.0
        for index in range(len(points) - 1):
            x1, y1 = points[index]
            x2, y2 = points[index + 1]
            seg = math.hypot(x2 - x1, y2 - y1)
            lengths.append(seg)
            total += seg
        if total <= 1e-6:
            return points[0]
        target = total * max(0.0, min(1.0, fraction))
        walked = 0.0
        for index, seg in enumerate(lengths):
            if walked + seg >= target:
                x1, y1 = points[index]
                x2, y2 = points[index + 1]
                if seg <= 1e-6:
                    return x1, y1
                t = (target - walked) / seg
                return x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            walked += seg
        return points[-1]

    def _spawn_break_pieces(self, cx, cy):
        if self.canvas is None:
            return
        count = max(4, min(25, int(self.break_shards_count)))
        for _ in range(count):
            angle = random.uniform(0.0, math.tau)
            speed = random.uniform(3.5, 12.0)
            size = random.uniform(3.0, 9.0)
            local = []
            for corner in range(3):
                corner_angle = math.tau * corner / 3.0
                corner_angle += random.uniform(-0.45, 0.45)
                corner_radius = size * random.uniform(0.55, 1.2)
                local.append(
                    (
                        math.cos(corner_angle) * corner_radius,
                        math.sin(corner_angle) * corner_radius,
                    )
                )
            color = random.choice(
                ("#FFFFFF", "#E8E8EE", "#D0D0D8", "#B9B9C2")
            )
            item = self.canvas.create_polygon(
                cx,
                cy,
                cx,
                cy,
                cx,
                cy,
                fill=color,
                outline="",
                tags="breakfx",
            )
            piece = {
                "x": cx,
                "y": cy,
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed - random.uniform(1.0, 3.5),
                "angle": random.uniform(0.0, 360.0),
                "omega": random.uniform(-12.0, 12.0),
                "points": local,
                "item": item,
            }
            self._coords_break_piece(piece)
            self.break_pieces.append(piece)
        while len(self.break_pieces) > 400:
            old = self.break_pieces.pop(0)
            try:
                self.canvas.delete(old["item"])
            except Exception:
                pass

    def _update_break_pieces(self, k):
        if not self.break_pieces or self.canvas is None:
            return
        screen_w = self._screen_w or 1920
        screen_h = self._screen_h or 1080
        alive = []
        for piece in self.break_pieces:
            piece["vy"] += 0.42 * k
            piece["vx"] *= 0.996
            piece["vy"] *= 0.999
            piece["x"] += piece["vx"] * k
            piece["y"] += piece["vy"] * k
            piece["angle"] += piece["omega"] * k
            if (
                piece["y"] > screen_h + 60
                or piece["x"] < -100
                or piece["x"] > screen_w + 100
            ):
                try:
                    self.canvas.delete(piece["item"])
                except Exception:
                    pass
                continue
            self._coords_break_piece(piece)
            alive.append(piece)
        self.break_pieces = alive

    def _coords_break_piece(self, piece):
        angle = math.radians(piece["angle"])
        ca = math.cos(angle)
        sa = math.sin(angle)
        coords = []
        for px, py in piece["points"]:
            coords.append(piece["x"] + px * ca - py * sa)
            coords.append(piece["y"] + px * sa + py * ca)
        try:
            self.canvas.coords(piece["item"], *coords)
        except Exception:
            pass

    def _break_sound(self):
        beeps = [
            (random.randint(1400, 2200), random.randint(25, 35))
            for _ in range(random.randint(2, 3))
        ]

        def run():
            if winsound is None:
                return
            if not self._sound_lock.acquire(False):
                return
            try:
                for frequency, duration in beeps:
                    winsound.Beep(frequency, duration)
            except Exception:
                pass
            finally:
                self._sound_lock.release()

        try:
            threading.Thread(target=run, daemon=True).start()
        except Exception:
            pass

    def _break_impulse(self, cx, cy):
        if self.mode not in ("gravity", "blackhole"):
            return
        radius = 220.0
        for body in self.bodies:
            dx = body["x"] - cx
            dy = body["y"] - cy
            dist = math.hypot(dx, dy)
            if dist <= 1e-3 or dist > radius:
                continue
            power = 1.0 - dist / radius
            nx = dx / dist
            ny = dy / dist
            body["vx"] += nx * (16.0 * power + 3.0)
            body["vy"] += ny * (16.0 * power + 3.0) - 7.0 * power
            body["omega"] += random.uniform(-8.0, 8.0) * power

    def clear_trip_clones(self):
        if not self.trip_on or self.trip_canvas is None:
            return
        self._spawn_trip_clones()

    def _ensure_trip_windows(self):
        if self._screen_w <= 0 or self._screen_h <= 0:
            self._refresh_metrics()
        if self.trip_color_win is None:
            self.trip_color_win = tk.Toplevel(self.app)
            self.trip_color_win.overrideredirect(True)
            self.trip_color_win.geometry(
                format_geometry(
                    self._screen_w,
                    self._screen_h,
                    self._virtual_x,
                    self._virtual_y,
                )
            )
            try:
                self.trip_color_win.attributes("-topmost", True)
                self.trip_color_win.attributes("-alpha", 0.38)
            except Exception:
                pass
            self.trip_color_canvas = tk.Canvas(
                self.trip_color_win,
                bg="#FF00AA",
                highlightthickness=0,
                bd=0,
            )
            self.trip_color_canvas.pack(fill="both", expand=True)

        if self.trip_win is None:
            self.trip_win = tk.Toplevel(self.app)
            self.trip_win.overrideredirect(True)
            self.trip_win.geometry(
                format_geometry(
                    self._screen_w,
                    self._screen_h,
                    self._virtual_x,
                    self._virtual_y,
                )
            )
            try:
                self.trip_win.attributes("-topmost", True)
            except Exception:
                pass
            try:
                self.trip_win.wm_attributes("-transparentcolor", KEY_HEX)
            except Exception:
                pass
            self.trip_canvas = tk.Canvas(
                self.trip_win, bg=KEY_HEX, highlightthickness=0, bd=0
            )
            self.trip_canvas.pack(fill="both", expand=True)

        self._raise_app()
        try:
            self.app.after(150, self._raise_app)
            self.app.after(450, self._raise_app)
        except Exception:
            pass

    def _build_trip_sprites(self):
        if self._trip_sprites:
            return
        names = self._desktop_names()
        cell_w, _cell_h = self.engine.item_spacing()
        scale = max(0.9, min(2.0, float(cell_w) / 75.0))
        icon_cache = {}
        sprites = []
        seen_paths = set()
        for path in names.values():
            if path in seen_paths:
                continue
            seen_paths.add(path)
            icon = icon_cache.get(path)
            if icon is None and path not in icon_cache:
                try:
                    icon = extract_file_icon_hd(path)
                except Exception:
                    icon = None
                icon_cache[path] = icon
            label = os.path.splitext(os.path.basename(path))[0]
            sprites.append(build_icon_sprite(icon, label or "Icon", scale))
            if len(sprites) >= 12:
                break
        if not sprites:
            for label in ("NSTools", "No Sense", "Pixel", "Void", "Trip"):
                sprites.append(build_icon_sprite(None, label, scale))
        self._trip_sprites = sprites

    def _clone_motion(self):
        width = self._screen_w
        height = self._screen_h
        edge = random.choice(("left", "right", "top", "bottom"))
        speed = random.uniform(1.6, 3.6) * (0.5 + self.trip_speed * 0.12)
        if edge == "left":
            return (
                -80.0,
                random.uniform(0.0, height),
                speed,
                random.uniform(-0.5, 0.5) * speed,
            )
        if edge == "right":
            return (
                width + 80.0,
                random.uniform(0.0, height),
                -speed,
                random.uniform(-0.5, 0.5) * speed,
            )
        if edge == "top":
            return (
                random.uniform(0.0, width),
                -80.0,
                random.uniform(-0.5, 0.5) * speed,
                speed,
            )
        return (
            random.uniform(0.0, width),
            height + 80.0,
            random.uniform(-0.5, 0.5) * speed,
            -speed,
        )

    def _spawn_trip_clones(self):
        if self.trip_canvas is None:
            return
        for clone in self.trip_clones:
            try:
                self.trip_canvas.delete(clone["item"])
            except Exception:
                pass
        self.trip_clones = []
        for _ in range(self.trip_target_clones):
            self._add_trip_clone()

    def _add_trip_clone(self):
        if self.trip_canvas is None or not self._trip_sprites:
            return
        x, y, vx, vy = self._clone_motion()
        index = random.randrange(len(self._trip_sprites))
        angle = random.uniform(0.0, 360.0)
        bucket = int(angle // 6) % 60
        photo = self._trip_photo(index, bucket)
        item = self.trip_canvas.create_image(
            x, y, image=photo, anchor="center"
        )
        self.trip_clones.append(
            {
                "x": x,
                "y": y,
                "vx": vx,
                "vy": vy,
                "angle": angle,
                "omega": random.uniform(-3.0, 3.0),
                "index": index,
                "item": item,
                "bucket": bucket,
                "photo": photo,
            }
        )

    def _trip_photo(self, index, bucket):
        key = (index, bucket)
        photo = self._trip_photos.get(key)
        if photo is not None:
            return photo
        sprite = self._trip_sprites[index]
        rotated = sprite.rotate(
            -bucket * 6.0, resample=Image.BILINEAR, expand=True
        )
        mask = rotated.split()[3].point(
            lambda alpha: 255 if alpha > 110 else 0
        )
        background = Image.new("RGB", rotated.size, KEY_RGB)
        background.paste(rotated, mask=mask)
        photo = ImageTk.PhotoImage(background)
        self._trip_photos[key] = photo
        if len(self._trip_photos) > 360:
            self._trip_photos.pop(next(iter(self._trip_photos)))
        return photo

    def _recycle_trip_clone(self, clone):
        x, y, vx, vy = self._clone_motion()
        clone["x"] = x
        clone["y"] = y
        clone["vx"] = vx
        clone["vy"] = vy
        clone["omega"] = random.uniform(-3.0, 3.0)
        clone["index"] = random.randrange(len(self._trip_sprites))
        clone["angle"] = random.uniform(0.0, 360.0)
        clone["bucket"] = int(clone["angle"] // 6) % 60
        photo = self._trip_photo(clone["index"], clone["bucket"])
        clone["photo"] = photo
        try:
            self.trip_canvas.itemconfigure(
                clone["item"],
                image=photo,
            )
        except Exception:
            pass

    def _update_trip(self, k):
        if not self.trip_on:
            return
        self.trip_phase = (
            self.trip_phase + 0.0035 * self.trip_speed * k
        ) % 1.0
        red, green, blue = colorsys.hsv_to_rgb(self.trip_phase, 0.9, 1.0)
        color = "#{:02x}{:02x}{:02x}".format(
            int(red * 255), int(green * 255), int(blue * 255)
        )
        if self.trip_color_canvas is not None:
            try:
                self.trip_color_canvas.configure(bg=color)
            except Exception:
                pass
        if self.trip_canvas is None:
            return
        for clone in self.trip_clones:
            clone["x"] += clone["vx"] * k
            clone["y"] += clone["vy"] * k
            clone["angle"] += clone["omega"] * k
            self.trip_canvas.coords(
                clone["item"], clone["x"], clone["y"]
            )
            bucket = int(clone["angle"] // 6) % 60
            if bucket != clone["bucket"]:
                clone["bucket"] = bucket
                photo = self._trip_photo(clone["index"], bucket)
                clone["photo"] = photo
                self.trip_canvas.itemconfigure(
                    clone["item"],
                    image=photo,
                )
            if (
                clone["x"] < -220
                or clone["x"] > self._screen_w + 220
                or clone["y"] < -220
                or clone["y"] > self._screen_h + 220
            ):
                self._recycle_trip_clone(clone)

    def reset(self):
        self.stop(restore=True)


class NSToolsApp(ctk.CTk):
    def __init__(self):
        try:
            ctk.deactivate_automatic_dpi_awareness()
            enable_dpi_awareness()
            ctk.set_widget_scaling(1.0)
            ctk.set_window_scaling(1.0)
            ctk.set_appearance_mode("dark")
        except Exception:
            pass
        super().__init__(fg_color=BG)

        try:
            icon_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)), "nstools.ico"
            )
            generate_app_icon(icon_path)
            if os.path.exists(icon_path):
                try:
                    self.iconbitmap(icon_path)
                except Exception:
                    pass
                try:
                    with Image.open(icon_path) as ico:
                        icon_image = ico.convert("RGBA").resize(
                            (64, 64), Image.LANCZOS
                        )
                    self._icon_photo = ImageTk.PhotoImage(icon_image)
                    self.wm_iconphoto(True, self._icon_photo)
                except Exception:
                    pass
        except Exception:
            pass

        self.title("NSTools")
        work = get_work_area()
        work_w = max(1, work.right - work.left)
        work_h = max(1, work.bottom - work.top)
        width = min(1220, max(480, work_w - 40))
        height = min(580, max(300, work_h - 40))
        if work_w - 40 < 480:
            width = max(320, work_w - 40)
        if work_h - 40 < 300:
            height = max(240, work_h - 40)
        pos_x = work.left + max(0, (work_w - width) // 2)
        pos_y = work.top + max(0, (work_h - height) // 2)
        self.geometry(format_geometry(width, height, pos_x, pos_y))
        self.resizable(False, False)
        self.configure(fg_color=BG)
        self._window_width = width
        self._content_width = max(360, width - 50)
        self._card_width = max(
            104, min(272, (self._content_width - 84) // 4)
        )
        self._card_height = 364
        self._scroll_height = max(220, height - 180)

        self._bg = tk.Canvas(self, bg=BG, bd=0, highlightthickness=0)
        self._bg.place(x=0, y=0, relwidth=1, relheight=1)
        self._particles = []
        self._line_pool = []
        self._cursor_lines = []
        self._lines_used = 0
        self._cursor_used = 0
        self._particles_ready = False

        self._runaway_switch = None

        self._runaway_on = False

        self.engine = IconEngine()
        self.engine.start()
        self.effects = PhysicsOverlay(self, self.engine, self._gravity_aborted)

        self._switching = False
        self._intro_played = False
        self._closed = False
        self._scroll_pause_until = 0.0
        self._card_columns = 1
        self._cards = []
        self._slider_specs = []

        self.welcome = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.welcome.place(relx=0.5, rely=0.5, anchor="center")
        self._build_welcome()

        self.scroll = ctk.CTkScrollableFrame(
            self,
            width=self._content_width,
            height=self._scroll_height,
            fg_color="transparent",
            scrollbar_fg_color=BG,
            scrollbar_button_color="#383840",
            scrollbar_button_hover_color="#7A7A85",
            corner_radius=0,
        )
        self.scroll.grid_columnconfigure(0, weight=1)
        self.scroll.grid_columnconfigure(2, weight=1)

        try:
            self.scroll._scrollbar.configure(width=8)
            self.scroll._parent_canvas.configure(yscrollincrement=16)
            for sequence in (
                "<ButtonPress-1>",
                "<B1-Motion>",
                "<ButtonRelease-1>",
            ):
                self.scroll._scrollbar.bind(
                    sequence, self._pause_scroll, add="+"
                )
        except Exception:
            pass

        self.grid_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.grid_frame.grid(row=0, column=1, pady=6)

        self.header_status = ctk.CTkLabel(
            self,
            text="\u25cf  Idle",
            font=("Segoe UI", 11),
            text_color=DIM,
        )
        self.reset_all_btn = ctk.CTkButton(
            self,
            text="\u21ba  Reset All",
            width=112,
            height=30,
            corner_radius=10,
            fg_color=CARD_BG,
            hover_color="#FFFFFF",
            border_width=1,
            border_color=CARD_BORDER,
            text_color="#E6E6E8",
            font=("Segoe UI", 12),
            command=self._reset_all,
        )
        self.reset_all_btn.bind(
            "<Enter>",
            lambda _e: self.reset_all_btn.configure(text_color="#101012"),
            add="+",
        )
        self.reset_all_btn.bind(
            "<Leave>",
            lambda _e: self.reset_all_btn.configure(text_color="#E6E6E8"),
            add="+",
        )

        self.default_params_btn = ctk.CTkButton(
            self,
            text="\u21ba  Default Params",
            width=148,
            height=30,
            corner_radius=10,
            fg_color=CARD_BG,
            hover_color="#FFFFFF",
            border_width=1,
            border_color=CARD_BORDER,
            text_color="#E6E6E8",
            font=("Segoe UI", 12),
            command=self._default_params,
        )
        self.default_params_btn.bind(
            "<Enter>",
            lambda _e: self.default_params_btn.configure(
                text_color="#101012"
            ),
            add="+",
        )
        self.default_params_btn.bind(
            "<Leave>",
            lambda _e: self.default_params_btn.configure(
                text_color="#E6E6E8"
            ),
            add="+",
        )

        self._build_footer()
        self._build_cards()
        self._update_dots()

        self.protocol("WM_DELETE_WINDOW", self._on_close)

        try:
            self.unbind_all("<MouseWheel>")
        except Exception:
            pass
        self.bind_all("<MouseWheel>", self._on_mousewheel, add="+")

        self.after(120, self._initial_link)
        self.after(1600, self._poll_link)

        self.tk.call("lower", self._bg._w)
        self.after(40, self._bg_tick)

        text_items = self._prepare_fade_many(
            [self.welcome_title, self.welcome_sub, self.disclaimer]
        )
        button_items = self._prepare_fade(self.start_btn)

        def button_slide(eased):
            self.start_btn.place_configure(
                y=int(round(210.0 + 50.0 * (1.0 - eased)))
            )

        self.after(40, lambda: self._run_fade(text_items, 0.55))
        self.after(290, lambda: self._run_fade(button_items, 0.6, button_slide))

    def _create_particles(self):
        width = max(self.winfo_width(), 1)
        height = max(self.winfo_height(), 1)
        self._particles = []
        self._line_pool = []
        self._cursor_lines = []
        self._lines_used = 0
        self._cursor_used = 0

        for _ in range(170):
            self._line_pool.append(
                self._bg.create_line(0, 0, 0, 0, fill=BG, width=1)
            )
        for _ in range(12):
            self._cursor_lines.append(
                self._bg.create_line(0, 0, 0, 0, fill=BG, width=1)
            )

        for _ in range(32):
            radius = random.uniform(1.2, 3.6)
            x = random.uniform(radius, max(width - radius, radius + 1))
            y = random.uniform(radius, max(height - radius, radius + 1))
            oid = self._bg.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill=random.choice(PARTICLE_COLORS),
                outline="",
            )
            self._particles.append(
                {
                    "id": oid,
                    "x": x,
                    "y": y,
                    "r": radius,
                    "vx": random.uniform(-0.22, 0.22),
                    "vy": random.uniform(-0.22, 0.22),
                }
            )

    def _bg_tick(self):
        if self._closed:
            return
        if not self._particles_ready:
            if self.winfo_width() < 400 or self.winfo_height() < 300:
                self.after(16, self._bg_tick)
                return
            self._particles_ready = True
            self._create_particles()

        if time.monotonic() < self._scroll_pause_until:
            self.after(16, self._bg_tick)
            return

        width = max(self.winfo_width(), 1)
        height = max(self.winfo_height(), 1)
        nodes = self._particles

        for node in nodes:
            node["x"] += node["vx"]
            node["y"] += node["vy"]
            radius = node["r"]
            if node["x"] < radius:
                node["x"] = radius
                node["vx"] = abs(node["vx"])
            elif node["x"] > width - radius:
                node["x"] = width - radius
                node["vx"] = -abs(node["vx"])
            if node["y"] < radius:
                node["y"] = radius
                node["vy"] = abs(node["vy"])
            elif node["y"] > height - radius:
                node["y"] = height - radius
                node["vy"] = -abs(node["vy"])
            self._bg.coords(
                node["id"],
                node["x"] - radius,
                node["y"] - radius,
                node["x"] + radius,
                node["y"] + radius,
            )

        px = self.winfo_pointerx() - self.winfo_rootx()
        py = self.winfo_pointery() - self.winfo_rooty()
        inside = 0 <= px <= width and 0 <= py <= height
        nearby = []

        if inside:
            for node in nodes:
                dx = px - node["x"]
                dy = py - node["y"]
                dist_sq = dx * dx + dy * dy
                if dist_sq < 170.0 * 170.0:
                    nearby.append((dist_sq, node))
                    if dist_sq > 1.0:
                        dist = math.sqrt(dist_sq)
                        node["vx"] += dx / dist * 0.004
                        node["vy"] += dy / dist * 0.004
            nearby.sort(key=lambda item: item[0])

        used = 0
        threshold = 190.0
        pool = self._line_pool
        count = len(nodes)
        for i in range(count):
            first = nodes[i]
            for j in range(i + 1, count):
                second = nodes[j]
                dx = first["x"] - second["x"]
                dy = first["y"] - second["y"]
                dist_sq = dx * dx + dy * dy
                if dist_sq >= threshold * threshold:
                    continue
                if used >= len(pool):
                    break
                dist = math.sqrt(dist_sq)
                color = mix_color(
                    "#232328", "#686872", 1.0 - dist / threshold
                )
                item = pool[used]
                self._bg.coords(
                    item, first["x"], first["y"], second["x"], second["y"]
                )
                self._bg.itemconfigure(item, fill=color, state="normal")
                used += 1

        if used < self._lines_used:
            for index in range(used, self._lines_used):
                self._bg.itemconfigure(pool[index], state="hidden")
        self._lines_used = used

        used_cursor = 0
        cursor_pool = self._cursor_lines
        if inside:
            for _dist_sq, node in nearby[: len(cursor_pool)]:
                item = cursor_pool[used_cursor]
                self._bg.coords(item, node["x"], node["y"], px, py)
                self._bg.itemconfigure(
                    item, fill="#686872", state="normal"
                )
                used_cursor += 1
        if used_cursor < self._cursor_used:
            for index in range(used_cursor, self._cursor_used):
                self._bg.itemconfigure(cursor_pool[index], state="hidden")
        self._cursor_used = used_cursor

        self.after(16, self._bg_tick)

    def _build_welcome(self):
        self.welcome.configure(width=420, height=300)
        self.welcome.pack_propagate(False)

        self.welcome_title = ctk.CTkLabel(
            self.welcome,
            text="NSTools",
            font=("Segoe UI", 42, "bold"),
            text_color=TEXT,
        )
        self.welcome_title.place(relx=0.5, y=78, anchor="center")

        self.welcome_sub = ctk.CTkLabel(
            self.welcome,
            text="no sense tools",
            font=("Segoe UI", 14),
            text_color=MUTED,
        )
        self.welcome_sub.place(relx=0.5, y=124, anchor="center")

        self.start_btn = ctk.CTkButton(
            self.welcome,
            text="Start",
            width=150,
            height=46,
            corner_radius=12,
            fg_color=CARD_BG,
            hover_color="#FFFFFF",
            border_width=1,
            border_color="#45454D",
            text_color=TEXT,
            font=("Segoe UI", 15),
            command=self._start,
        )
        self.start_btn.place(relx=0.5, y=210, anchor="center")
        self.start_btn.bind(
            "<Enter>",
            lambda _e: self.start_btn.configure(text_color="#101012"),
            add="+",
        )
        self.start_btn.bind(
            "<Leave>",
            lambda _e: self.start_btn.configure(text_color=TEXT),
            add="+",
        )

        self.disclaimer = ctk.CTkFrame(self, fg_color="transparent")
        ctk.CTkLabel(
            self.disclaimer,
            text="\u26a0 PHOTOSENSITIVITY WARNING",
            font=("Segoe UI", 9, "bold"),
            text_color="#C87A7A",
            anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            self.disclaimer,
            text="This software contains flashing lights, aggressive "
            "color strobes, and rapid motion effects that may trigger "
            "seizures in people with photosensitive epilepsy. Use with "
            "caution.",
            font=("Segoe UI", 9),
            text_color="#A97C7C",
            anchor="w",
            justify="left",
            wraplength=340,
        ).pack(anchor="w", pady=(2, 0))
        self.disclaimer.place(x=28, rely=1.0, y=-26, anchor="sw")

    def _start(self):
        if self._switching or self._intro_played:
            return
        self._switching = True
        self._fade_out(self.disclaimer, 0.2)
        self._fade_out(self.welcome, 0.24, self._show_main)

    def _show_main(self):
        self.welcome.place_forget()
        try:
            self.disclaimer.place_forget()
        except Exception:
            pass

        for card in self._cards:
            card.grid_configure(pady=18)

        items = self._prepare_fade_many(
            [
                self.header_status,
                self.reset_all_btn,
                self.default_params_btn,
                self.signature,
                self.status,
            ]
        )
        self.scroll.place(relx=0.5, rely=0.46, anchor="center")
        self.header_status.place(x=26, y=22, anchor="nw")
        self.reset_all_btn.place(relx=1.0, x=-26, y=18, anchor="ne")
        self.default_params_btn.place(
            relx=1.0, x=-150, y=18, anchor="ne"
        )
        self.signature.place(relx=0.0, rely=1.0, x=26, y=-22, anchor="sw")
        self.status.place(relx=1.0, rely=1.0, x=-26, y=-24, anchor="se")
        try:
            self._bg.lower()
            self.scroll.lift()
        except Exception:
            pass

        def card_slide(eased):
            pad = int(round(8.0 + 10.0 * (1.0 - eased)))
            for card in self._cards:
                card.grid_configure(pady=pad)

        self._run_fade(items, 0.5, card_slide)
        self._switching = False
        self._intro_played = True

    def _build_footer(self):
        self.signature = ctk.CTkFrame(self, fg_color="transparent")

        ctk.CTkLabel(
            self.signature,
            text="NSTools",
            font=("Segoe UI", 18, "bold"),
            text_color=TEXT,
        ).pack(side="left")

        ctk.CTkLabel(
            self.signature,
            text="No Sense Tools",
            font=("Segoe UI", 10),
            text_color=DIM,
        ).pack(side="left", padx=(8, 0), pady=(7, 0))

        self.status = ctk.CTkLabel(
            self,
            text="\u25cf  Explorer not found",
            font=("Segoe UI", 11),
            text_color=DIM,
        )

    def _build_cards(self):
        self._runaway_card = self._add_card(
            0,
            "Runaway Icons",
            "Desktop icons flee from your cursor",
            self._on_runaway_toggle,
            self._build_runaway_controls,
            self.engine.reset,
        )
        self._runaway_switch = self._runaway_card["switch"]

        self._gravity_card = self._add_card(
            1,
            "Gravity Icons",
            "Desktop icons fall, collide and spin",
            self._on_gravity_toggle,
            self._build_gravity_controls,
            self._reset_gravity,
        )
        self._gravity_switch = self._gravity_card["switch"]

        self._blackhole_card = self._add_card(
            2,
            "Black Hole",
            "Spawns a vortex that pulls and spins icons",
            self._on_blackhole_toggle,
            self._build_blackhole_controls,
            self._reset_blackhole,
        )
        self._blackhole_switch = self._blackhole_card["switch"]

        self._snake_card = self._add_card(
            3,
            "Icon Snake",
            "Icons form a snake and slither around",
            self._on_snake_toggle,
            self._build_snake_controls,
            self._reset_snake,
        )
        self._snake_switch = self._snake_card["switch"]

        self._geese_card = self._add_card(
            4,
            "Pixel Geese",
            "Tiny pixel geese roam your screen & walls",
            self._on_geese_toggle,
            self._build_geese_controls,
            self._respawn_geese,
            "\u21ba Geese",
            "\u21ba Params",
            self._reset_geese_params,
        )
        self._geese_switch = self._geese_card["switch"]

        self._trip_card = self._add_card(
            5,
            "Screen Trip",
            "Aggressive rainbow strobes & phantom icon clones",
            self._on_trip_toggle,
            self._build_trip_controls,
            self._clear_trip,
            "\u21ba Clear",
            "\u21ba Params",
            self._reset_trip_params,
        )
        self._trip_switch = self._trip_card["switch"]

        self._break_card = self._add_card(
            6,
            "Break Screen",
            "Click anywhere to crack & shatter glass",
            self._on_break_toggle,
            self._build_break_controls,
            self._clear_break,
            "\u21ba Clear",
            "\u21ba Params",
            self._reset_break_params,
        )
        self._break_switch = self._break_card["switch"]

    def _add_card(
        self,
        index,
        title,
        description,
        command,
        build_controls,
        reset_command,
        reset_text="\u21ba Reset",
        secondary_text=None,
        secondary_command=None,
    ):
        card = ctk.CTkFrame(
            self.grid_frame,
            fg_color=CARD_BG,
            border_width=1,
            border_color=CARD_BORDER,
            corner_radius=16,
            width=self._card_width,
            height=self._card_height,
        )
        card.grid(row=index // 4, column=index % 4, padx=8, pady=8, sticky="nw")
        card.pack_propagate(False)

        head = ctk.CTkFrame(card, fg_color=CARD_BG)
        head.pack(fill="x", padx=18, pady=(16, 10))
        head.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            head,
            text=title,
            font=("Segoe UI", 17, "bold"),
            text_color=TEXT,
            anchor="w",
            justify="left",
        ).grid(row=0, column=0, sticky="w")

        dot = ctk.CTkLabel(
            head,
            text="\u25cf",
            font=("Segoe UI", 9),
            text_color="#3E3E45",
        )
        dot.grid(row=0, column=1, sticky="ne", padx=(8, 0))

        ctk.CTkLabel(
            head,
            text=description,
            font=("Segoe UI", 12),
            text_color=MUTED,
            anchor="w",
            justify="left",
            wraplength=max(70, self._card_width - 52),
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 0))

        self._divider(card, pady=(0, 10))

        controls = ctk.CTkFrame(card, fg_color=CARD_BG)
        controls.pack(fill="x", padx=18, pady=(0, 10))
        build_controls(controls)

        self._divider(card, pady=(0, 10))

        if secondary_text is None:
            self._invert_button(card, reset_text, reset_command)
        else:
            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=18, pady=(12, 0))
            first = self._make_invert_button(
                row, reset_text, reset_command
            )
            first.pack(side="left", expand=True, fill="x", padx=(0, 4))
            second = self._make_invert_button(
                row, secondary_text, secondary_command
            )
            second.pack(side="left", expand=True, fill="x", padx=(4, 0))

        bottom = ctk.CTkFrame(card, fg_color=CARD_BG)
        bottom.pack(side="bottom", fill="x", padx=18, pady=(0, 14))

        ctk.CTkFrame(
            bottom, fg_color="#2C2C30", height=1, corner_radius=0
        ).pack(fill="x", pady=(0, 12))

        row = ctk.CTkFrame(bottom, fg_color=CARD_BG)
        row.pack(fill="x")

        ctk.CTkLabel(
            row,
            text="Enabled",
            font=("Segoe UI", 12),
            text_color=MUTED,
        ).pack(side="left")

        switch = ctk.CTkSwitch(
            row,
            text="",
            width=48,
            height=26,
            switch_width=44,
            switch_height=24,
            corner_radius=12,
            border_width=0,
            fg_color=TRACK,
            progress_color=TEXT,
            button_color=MUTED,
            button_hover_color=TEXT,
        )
        switch.pack(side="right")
        switch.configure(command=lambda: command(switch))

        warning = ctk.CTkLabel(
            bottom,
            text="",
            font=("Segoe UI", 10),
            text_color="#E05A5A",
            anchor="w",
            justify="left",
            wraplength=max(70, self._card_width - 36),
            height=16,
        )
        warning.pack(fill="x", pady=(4, 0))

        self._install_hover(card)
        self._cards.append(card)
        return {
            "card": card,
            "switch": switch,
            "warning": warning,
            "dot": dot,
        }

    def _divider(self, parent, pady=(0, 10)):
        line = ctk.CTkFrame(
            parent, fg_color="#2C2C30", height=1, corner_radius=0
        )
        line.pack(fill="x", padx=18, pady=pady)

    def _make_invert_button(self, parent, text, command):
        button = ctk.CTkButton(
            parent,
            text=text,
            height=34,
            corner_radius=10,
            fg_color="#26262A",
            hover_color="#FFFFFF",
            border_width=1,
            border_color="#3A3A3F",
            text_color="#E6E6E8",
            font=("Segoe UI", 12),
            command=command,
        )
        button.bind(
            "<Enter>", lambda _e: button.configure(text_color="#101012"), add="+"
        )
        button.bind(
            "<Leave>", lambda _e: button.configure(text_color="#E6E6E8"), add="+"
        )
        return button

    def _invert_button(self, parent, text, command):
        button = self._make_invert_button(parent, text, command)
        button.pack(fill="x", padx=18, pady=(12, 0))
        return button

    def _install_hover(self, card):
        def enter(_event=None):
            card.configure(border_color="#FFFFFF")

        def leave(_event=None):
            self.after(15, lambda: self._check_hover_exit(card))

        def walk(widget):
            widget.bind("<Enter>", enter, add="+")
            widget.bind("<Leave>", leave, add="+")
            for child in widget.winfo_children():
                walk(child)

        walk(card)

    def _check_hover_exit(self, card):
        if self._closed:
            return
        if not card.winfo_exists():
            return
        if not self._pointer_inside(card):
            card.configure(border_color=CARD_BORDER)

    def _pointer_inside(self, widget):
        try:
            x, y = widget.winfo_pointerxy()
            under = widget.winfo_containing(x, y)
        except Exception:
            return False
        while under is not None:
            if under is widget:
                return True
            under = getattr(under, "master", None)
        return False

    def _slider_block(
        self, parent, name, low, high, initial, unit, callback, decimals=0
    ):
        block = ctk.CTkFrame(parent, fg_color=CARD_BG)

        top = ctk.CTkFrame(block, fg_color=CARD_BG)
        top.pack(fill="x")

        ctk.CTkLabel(
            top,
            text=name,
            font=("Segoe UI", 11),
            text_color=MUTED,
            anchor="w",
        ).pack(side="left")

        pattern = "{:.0f}" if decimals == 0 else "{:.1f}"
        value_label = ctk.CTkLabel(
            top,
            text=pattern.format(initial) + unit,
            font=("Consolas", 11),
            text_color="#D5D5DA",
        )
        value_label.pack(side="right")

        span = high - low
        steps = int(round(span)) if decimals == 0 else int(round(span * 10))

        def on_change(raw):
            value = round(float(raw), decimals)
            value_label.configure(text=pattern.format(value) + unit)
            callback(value)

        slider = ctk.CTkSlider(
            block,
            from_=low,
            to=high,
            number_of_steps=steps,
            height=18,
            corner_radius=9,
            fg_color=TRACK,
            progress_color=TEXT,
            button_color="#FFFFFF",
            button_hover_color="#FFFFFF",
            command=on_change,
        )
        slider.set(initial)
        slider.pack(fill="x", pady=(7, 0))
        block.slider_widget = slider
        try:
            self._slider_specs.append(
                {"slider": slider, "initial": initial, "setter": on_change}
            )
        except AttributeError:
            pass
        return block

    def _build_runaway_controls(self, parent):
        radius = self._slider_block(
            parent, "Radius", 50, 400, 150, " px", self.engine.set_radius
        )
        radius.pack(fill="x", pady=(0, 10))

        speed = self._slider_block(
            parent, "Speed", 5, 60, 24, " px", self.engine.set_speed
        )
        speed.pack(fill="x")

    def _build_gravity_controls(self, parent):
        gravity = self._slider_block(
            parent, "Gravity", 0.2, 2.5, 1.0, "", self.effects.set_gravity, decimals=1
        )
        gravity.pack(fill="x", pady=(0, 10))

        bounciness = self._slider_block(
            parent,
            "Bounciness",
            0.2,
            0.9,
            0.6,
            "",
            self.effects.set_bounciness,
            decimals=1,
        )
        bounciness.pack(fill="x")

    def _build_blackhole_controls(self, parent):
        pull = self._slider_block(
            parent,
            "Pull Force",
            0.5,
            4.0,
            2.0,
            "",
            self.effects.set_pull,
            decimals=1,
        )
        pull.pack(fill="x", pady=(0, 10))

        swirl = self._slider_block(
            parent,
            "Swirl Speed",
            0.2,
            3.0,
            1.0,
            "",
            self.effects.set_swirl,
            decimals=1,
        )
        swirl.pack(fill="x")

    def _build_snake_controls(self, parent):
        speed = self._slider_block(
            parent,
            "Snake Speed",
            2.0,
            12.0,
            6.0,
            "",
            self.effects.set_snake_speed,
            decimals=1,
        )
        speed.pack(fill="x", pady=(0, 10))

        chaos = self._slider_block(
            parent,
            "Turn Chaos",
            0.1,
            1.0,
            0.5,
            "",
            self.effects.set_turn_chaos,
            decimals=1,
        )
        chaos.pack(fill="x")

    def runaway_active(self):
        return bool(self._runaway_on)

    def _refresh_locks(self):
        snake_on = bool(self._snake_switch.get())
        runaway_on = bool(self._runaway_switch.get())
        gravity_on = bool(self._gravity_switch.get())
        blackhole_on = bool(self._blackhole_switch.get())
        trip_on = bool(self._trip_switch.get())

        if trip_on:
            for card in (
                self._runaway_card,
                self._gravity_card,
                self._blackhole_card,
                self._snake_card,
            ):
                self._lock_card(card, "Incompatible with Screen Trip")
            self._unlock_card(self._trip_card)
            self._unlock_card(self._geese_card)
            return

        if snake_on:
            for card in (
                self._runaway_card,
                self._gravity_card,
                self._blackhole_card,
            ):
                self._lock_card(card, "Incompatible with Icon Snake")
            self._unlock_card(self._snake_card)
            self._lock_card(self._trip_card, "Incompatible with Icon Snake")
            self._unlock_card(self._geese_card)
            return

        if runaway_on or gravity_on or blackhole_on:
            self._lock_card(
                self._snake_card, "Incompatible with active mode"
            )
            self._lock_card(
                self._trip_card, "Incompatible with active mode"
            )
        else:
            self._unlock_card(self._snake_card)
            self._unlock_card(self._trip_card)

        self._unlock_card(self._runaway_card)
        self._unlock_card(self._geese_card)

        if gravity_on:
            self._lock_card(
                self._blackhole_card, "Incompatible with Gravity Icons"
            )
            self._unlock_card(self._gravity_card)
        elif blackhole_on:
            self._lock_card(
                self._gravity_card, "Incompatible with Black Hole"
            )
            self._unlock_card(self._blackhole_card)
        else:
            self._unlock_card(self._gravity_card)
            self._unlock_card(self._blackhole_card)

    def _lock_card(self, info, reason):
        switch = info["switch"]
        try:
            switch.configure(
                state="disabled",
                fg_color="#26262A",
                progress_color="#4A4A50",
                button_color="#3A3A3F",
                button_hover_color="#3A3A3F",
            )
        except Exception:
            pass
        info["warning"].configure(text=reason)

    def _unlock_card(self, info):
        switch = info["switch"]
        try:
            switch.configure(
                state="normal",
                fg_color=TRACK,
                progress_color=TEXT,
                button_color=MUTED,
                button_hover_color=TEXT,
            )
        except Exception:
            pass
        info["warning"].configure(text="")
        self._style_switch(switch, bool(switch.get()))

    def _on_gravity_toggle(self, switch):
        on = bool(switch.get())
        if on:
            if self.effects.start("gravity"):
                self._style_switch(switch, True)
                self._lock_card(
                    self._blackhole_card, "Incompatible with Gravity Icons"
                )
            else:
                switch.deselect()
                self._style_switch(switch, False)
        else:
            self.effects.stop_icons(restore=True)
            self._style_switch(switch, False)
            self._unlock_card(self._blackhole_card)
            if self._runaway_on:
                try:
                    self.engine.set_enabled(True)
                except Exception:
                    pass
            else:
                self.engine.forget_saved()
        self._update_status()
        self._update_dots()
        self._refresh_locks()

    def _on_blackhole_toggle(self, switch):
        on = bool(switch.get())
        if on:
            if self.effects.start("blackhole"):
                self._style_switch(switch, True)
                self._lock_card(self._gravity_card, "Incompatible with Black Hole")
            else:
                switch.deselect()
                self._style_switch(switch, False)
        else:
            self.effects.stop_icons(restore=True)
            self._style_switch(switch, False)
            self._unlock_card(self._gravity_card)
            if self._runaway_on:
                try:
                    self.engine.set_enabled(True)
                except Exception:
                    pass
            else:
                self.engine.forget_saved()
        self._update_status()
        self._update_dots()
        self._refresh_locks()

    def _gravity_aborted(self):
        for info in (self._gravity_card, self._blackhole_card):
            switch = info["switch"]
            try:
                switch.deselect()
            except Exception:
                pass
            self._style_switch(switch, False)
        self._unlock_card(self._gravity_card)
        self._unlock_card(self._blackhole_card)
        if self._runaway_on and not self.engine.is_enabled():
            try:
                self.engine.set_enabled(True)
            except Exception:
                pass
        elif not self._runaway_on:
            self.engine.forget_saved()
        self._update_status()
        self._update_dots()
        self._refresh_locks()

    def _reset_gravity(self):
        self.effects.stop_icons(restore=True)
        switch = self._gravity_switch
        if switch is not None and switch.get():
            switch.deselect()
            self._style_switch(switch, False)
        self._unlock_card(self._blackhole_card)
        if self._runaway_on and not self.engine.is_enabled():
            self.engine.set_enabled(True)
        elif not self._runaway_on:
            self.engine.forget_saved()
        self._update_status()
        self._update_dots()
        self._refresh_locks()

    def _reset_blackhole(self):
        self.effects.stop_icons(restore=True)
        switch = self._blackhole_switch
        if switch is not None and switch.get():
            switch.deselect()
            self._style_switch(switch, False)
        self._unlock_card(self._gravity_card)
        if self._runaway_on and not self.engine.is_enabled():
            try:
                self.engine.set_enabled(True)
            except Exception:
                pass
        elif not self._runaway_on:
            self.engine.forget_saved()
        self._update_status()
        self._update_dots()
        self._refresh_locks()

    def _on_snake_toggle(self, switch):
        on = bool(switch.get())
        if on:
            if self._trip_switch.get():
                switch.deselect()
                self._style_switch(switch, False)
                self._update_dots()
                self._refresh_locks()
                return
            if self.effects.start("snake"):
                self._style_switch(switch, True)
            else:
                switch.deselect()
                self._style_switch(switch, False)
        else:
            self.effects.stop_icons(restore=True)
            self._style_switch(switch, False)
            if self._runaway_on and not self.engine.is_enabled():
                try:
                    self.engine.set_enabled(True)
                except Exception:
                    pass
            elif not self._runaway_on:
                self.engine.forget_saved()
        self._update_status()
        self._update_dots()
        self._refresh_locks()

    def _reset_snake(self):
        self.effects.stop_icons(restore=True)
        switch = self._snake_switch
        if switch is not None and switch.get():
            switch.deselect()
            self._style_switch(switch, False)
        if self._runaway_on and not self.engine.is_enabled():
            try:
                self.engine.set_enabled(True)
            except Exception:
                pass
        elif not self._runaway_on:
            self.engine.forget_saved()
        self._update_status()
        self._update_dots()
        self._refresh_locks()

    def _update_dots(self):
        active = 0
        for info in (
            self._runaway_card,
            self._gravity_card,
            self._blackhole_card,
            self._snake_card,
            self._geese_card,
            self._trip_card,
            self._break_card,
        ):
            switch = info["switch"]
            try:
                on = bool(switch.get())
            except Exception:
                on = False
            info["dot"].configure(
                text_color="#FFFFFF" if on else "#3E3E45"
            )
            if on:
                active += 1

        if not hasattr(self, "header_status"):
            return
        if active:
            label = "module" if active == 1 else "modules"
            self.header_status.configure(
                text="\u25cf  {} {} active".format(active, label),
                text_color="#FFFFFF",
            )
        else:
            self.header_status.configure(
                text="\u25cf  Idle", text_color=DIM
            )

    def _reset_all(self):
        try:
            self.effects.stop(restore=True)
        except Exception:
            pass
        self._unlock_card(self._gravity_card)
        self._unlock_card(self._blackhole_card)
        for info in (
            self._runaway_card,
            self._gravity_card,
            self._blackhole_card,
            self._snake_card,
            self._geese_card,
            self._trip_card,
            self._break_card,
        ):
            switch = info["switch"]
            try:
                if switch.get():
                    switch.deselect()
            except Exception:
                pass
            self._style_switch(switch, False)
        self._runaway_on = False
        try:
            self.engine.set_enabled(False)
            self.engine.reset()
        except Exception:
            pass
        self._update_status()
        self._update_dots()
        self._refresh_locks()

    def _build_geese_controls(self, parent):
        count = self._slider_block(
            parent,
            "Geese Count",
            1,
            20,
            6,
            "",
            self.effects.set_geese_count,
        )
        count.pack(fill="x", pady=(0, 10))
        self._geese_count_slider = count.slider_widget

        speed = self._slider_block(
            parent,
            "Walk Speed",
            1.0,
            6.0,
            3.0,
            "",
            self.effects.set_walk_speed,
            decimals=1,
        )
        speed.pack(fill="x")
        self._geese_speed_slider = speed.slider_widget

    def _on_geese_toggle(self, switch):
        on = bool(switch.get())
        if on:
            if self.effects.start_geese():
                self._style_switch(switch, True)
            else:
                switch.deselect()
                self._style_switch(switch, False)
        else:
            self.effects.stop_geese()
            self._style_switch(switch, False)
        self._update_dots()

    def _respawn_geese(self):
        self.effects.respawn_geese()

    def _reset_geese_params(self):
        for widget, value in (
            (getattr(self, "_geese_count_slider", None), 6),
            (getattr(self, "_geese_speed_slider", None), 3.0),
        ):
            if widget is not None:
                self._set_slider_value(widget, value)
        self.effects.set_geese_count(6)
        self.effects.set_walk_speed(3.0)

    def _set_slider_value(self, widget, value):
        for spec in self._slider_specs:
            if spec["slider"] is widget:
                try:
                    spec["setter"](value)
                except Exception:
                    pass
                break
        try:
            widget.set(value)
        except Exception:
            pass

    def _default_params(self):
        for spec in self._slider_specs:
            try:
                spec["slider"].set(spec["initial"])
            except Exception:
                pass
            try:
                spec["setter"](spec["initial"])
            except Exception:
                pass

    def _build_trip_controls(self, parent):
        speed = self._slider_block(
            parent,
            "Trip Speed",
            1.0,
            10.0,
            5.0,
            "",
            self.effects.set_trip_speed,
            decimals=1,
        )
        speed.pack(fill="x", pady=(0, 10))
        self._trip_speed_slider = speed.slider_widget

        chaos = self._slider_block(
            parent,
            "Clone Chaos",
            10,
            60,
            30,
            "",
            self.effects.set_trip_count,
        )
        chaos.pack(fill="x")
        self._trip_count_slider = chaos.slider_widget

    def _on_trip_toggle(self, switch):
        on = bool(switch.get())
        if on:
            if self._snake_switch.get():
                switch.deselect()
                self._style_switch(switch, False)
                self._update_dots()
                self._refresh_locks()
                return
            if self.effects.start_trip():
                self._style_switch(switch, True)
            else:
                switch.deselect()
                self._style_switch(switch, False)
        else:
            self.effects.stop_trip()
            self._style_switch(switch, False)
        self._update_dots()
        self._refresh_locks()

    def _clear_trip(self):
        self.effects.clear_trip_clones()

    def _reset_trip_params(self):
        for widget, value in (
            (getattr(self, "_trip_speed_slider", None), 5.0),
            (getattr(self, "_trip_count_slider", None), 30),
        ):
            if widget is not None:
                self._set_slider_value(widget, value)
        self.effects.set_trip_speed(5.0)
        self.effects.set_trip_count(30)

    def _build_break_controls(self, parent):
        size = self._slider_block(
            parent,
            "Crack Size",
            60,
            250,
            130,
            " px",
            self.effects.set_break_size,
        )
        size.pack(fill="x", pady=(0, 10))
        self._break_size_slider = size.slider_widget

        shards = self._slider_block(
            parent,
            "Shards",
            4,
            25,
            12,
            "",
            self.effects.set_break_shards,
        )
        shards.pack(fill="x")
        self._break_shards_slider = shards.slider_widget

    def _on_break_toggle(self, switch):
        on = bool(switch.get())
        if on:
            if self.effects.start_break():
                self._style_switch(switch, True)
            else:
                switch.deselect()
                self._style_switch(switch, False)
        else:
            self.effects.stop_break()
            self._style_switch(switch, False)
        self._update_dots()

    def _clear_break(self):
        self.effects.clear_break()

    def _reset_break_params(self):
        for widget, value in (
            (getattr(self, "_break_size_slider", None), 130),
            (getattr(self, "_break_shards_slider", None), 12),
        ):
            if widget is not None:
                self._set_slider_value(widget, value)
        self.effects.set_break_size(130)
        self.effects.set_break_shards(12)

    def _collect_fade_items(self, root):
        items = []

        def walk(widget):
            attrs = FADE_ATTRS.get(type(widget).__name__, ())
            for attr in attrs:
                try:
                    value = widget.cget(attr)
                except Exception:
                    continue
                if (
                    isinstance(value, str)
                    and len(value) == 7
                    and value.startswith("#")
                ):
                    items.append([widget, attr, value])
            for child in widget.winfo_children():
                walk(child)

        walk(root)
        return items

    def _prepare_fade(self, root):
        items = self._collect_fade_items(root)
        for widget, attr, _target in items:
            self._safe_set(widget, attr, BG)
        return items

    def _prepare_fade_many(self, roots):
        items = []
        for root in roots:
            items.extend(self._collect_fade_items(root))
        for widget, attr, _target in items:
            self._safe_set(widget, attr, BG)
        return items

    def _run_fade(self, items, duration=0.5, on_frame=None, on_done=None):
        start = time.perf_counter()

        def frame():
            if self._closed:
                return
            t = min(1.0, (time.perf_counter() - start) / max(duration, 0.001))
            eased = 1.0 - (1.0 - t) ** 3
            for widget, attr, target in items:
                self._safe_set(widget, attr, mix_color(BG, target, eased))
            if on_frame is not None:
                on_frame(eased)
            if t < 1.0:
                self.after(16, frame)
            elif on_done is not None:
                on_done()

        frame()

    def _fade_out(self, root, duration=0.28, on_done=None):
        items = []
        for widget, attr, _target in self._collect_fade_items(root):
            try:
                current = widget.cget(attr)
            except Exception:
                continue
            if (
                isinstance(current, str)
                and len(current) == 7
                and current.startswith("#")
            ):
                items.append([widget, attr, current])

        start = time.perf_counter()

        def frame():
            if self._closed:
                return
            t = min(1.0, (time.perf_counter() - start) / max(duration, 0.001))
            eased = 1.0 - (1.0 - t) ** 3
            for widget, attr, start_color in items:
                self._safe_set(widget, attr, mix_color(start_color, BG, eased))
            if t < 1.0:
                self.after(16, frame)
            elif on_done is not None:
                on_done()

        frame()

    @staticmethod
    def _safe_set(widget, attribute, value):
        try:
            widget.configure(**{attribute: value})
        except Exception:
            pass

    def _style_switch(self, switch, on):
        if on:
            switch.configure(button_color="#18181A", button_hover_color="#26262A")
        else:
            switch.configure(button_color=MUTED, button_hover_color=TEXT)

    def _pause_scroll(self, _event=None):
        self._scroll_pause_until = time.monotonic() + 0.15

    def _on_mousewheel(self, event):
        if self._closed:
            return
        try:
            delta = int(event.delta / 120)
            if delta == 0:
                delta = 1 if event.delta > 0 else -1
            self._scroll_pause_until = time.monotonic() + 0.15
            self.scroll._parent_canvas.yview_scroll(-delta * 3, "units")
        except Exception:
            pass

    def _update_status(self, linked=None):
        if linked is None:
            linked = self.engine.is_linked()
        if linked:
            self.status.configure(
                text="\u25cf  Explorer linked", text_color="#D7D7DD"
            )
        else:
            self.status.configure(
                text="\u25cf  Explorer not found", text_color=WARN
            )

    def _initial_link(self):
        if self._closed:
            return
        try:
            self.engine.attach()
        except Exception:
            pass
        self._update_status()

    def _poll_link(self):
        if self._closed:
            return
        try:
            if not self.engine.is_linked():
                self.engine.attach()
            self._update_status()
        except Exception:
            pass

        switch = self._runaway_switch
        if (
            switch is not None
            and switch.get()
            and not self.engine.is_enabled()
            and not self.effects.is_active()
        ):
            switch.deselect()
            self._runaway_on = False
            self._style_switch(switch, False)

        if self._closed:
            return
        try:
            self.after(1600, self._poll_link)
        except Exception:
            pass

    def _on_runaway_toggle(self, switch):
        on = bool(switch.get())
        self._runaway_on = on
        self._style_switch(switch, on)

        if self.effects.is_active():
            if not on:
                self.engine.forget_saved()
            self._update_status()
            self._update_dots()
            self._refresh_locks()
            return

        if on and not self.engine.set_enabled(True):
            self._runaway_on = False
            switch.deselect()
            self._style_switch(switch, False)
            self._update_status(False)
            self._update_dots()
            self._refresh_locks()
            return
        if not on:
            self.engine.set_enabled(False)
        self._update_status()
        self._update_dots()
        self._refresh_locks()

    def _cancel_after_jobs(self):
        try:
            jobs = self.tk.splitlist(self.tk.call("after", "info"))
        except Exception:
            return
        for job in jobs:
            try:
                self.after_cancel(job)
            except Exception:
                pass

    def _cleanup(self):
        if getattr(self, "_closed", False):
            return
        self._closed = True
        self._cancel_after_jobs()
        try:
            self.unbind_all("<MouseWheel>")
        except Exception:
            pass
        try:
            self.effects.stop(restore=True)
        except Exception:
            pass
        try:
            pending = getattr(self.effects, "_saved", None)
            if pending:
                self.engine.restore_positions(pending)
                self.effects._saved = {}
        except Exception:
            pass
        try:
            self.engine.shutdown()
        except Exception:
            pass
        try:
            self._icon_photo = None
        except Exception:
            pass
        try:
            self.destroy()
        except Exception:
            pass

    def _on_close(self):
        self._cleanup()


def main():
    try:
        ctk.deactivate_automatic_dpi_awareness()
    except Exception:
        pass
    enable_dpi_awareness()
    try:
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        ctk.set_widget_scaling(1.0)
        ctk.set_window_scaling(1.0)
    except Exception:
        pass
    try:
        show_splash()
    except Exception:
        traceback.print_exc()
    app = None
    try:
        app = NSToolsApp()

        def _on_sigint(_signum, _frame):
            if app is not None and not getattr(app, "_closed", True):
                try:
                    app.after(0, app._on_close)
                except Exception:
                    pass

        try:
            signal.signal(signal.SIGINT, _on_sigint)
        except Exception:
            pass
        app.mainloop()
    except KeyboardInterrupt:
        pass
    finally:
        if app is not None:
            try:
                app._cleanup()
            except Exception:
                pass


if __name__ == "__main__":
    main()
