#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, re, csv, argparse
from pathlib import Path
from typing import Optional
import qrcode
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H
from PIL import Image, ImageDraw, ImageFont

def parse_color(s: str) -> str:
    if not s: return "black"
    s = s.strip()
    return s

def ec_map(level: str):
    level = (level or "M").upper()
    return {"L": ERROR_CORRECT_L, "M": ERROR_CORRECT_M, "Q": ERROR_CORRECT_Q, "H": ERROR_CORRECT_H}.get(level, ERROR_CORRECT_M)

def add_label(img: Image.Image, label: str, font_size: int = 28) -> Image.Image:
    if not label: return img
    draw_img = img.copy()
    draw = ImageDraw.Draw(draw_img)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", font_size)
    except Exception:
        font = ImageFont.load_default()
    tw, th = draw.textbbox((0,0), label, font=font)[2:]
    padding = 16
    new_w = max(draw_img.width, tw + padding*2)
    new_h = draw_img.height + th + padding*2
    canvas = Image.new("RGBA", (new_w, new_h), (255,255,255,0))
    qr_x = (new_w - draw_img.width)//2
    canvas.paste(draw_img, (qr_x, 0))
    draw2 = ImageDraw.Draw(canvas)
    draw2.rectangle([0, draw_img.height, new_w, new_h], fill=(255,255,255,255))
    text_x = (new_w - tw)//2
    text_y = draw_img.height + padding//2
    draw2.text((text_x, text_y), label, fill=(0,0,0), font=font)
    return canvas.convert("RGB")

def overlay_logo(qr_img: Image.Image, logo_path: str, rel_size: float = 0.2) -> Image.Image:
    if not logo_path or not os.path.isfile(logo_path): return qr_img
    logo = Image.open(logo_path).convert("RGBA")
    w = qr_img.width
    target = int(w * max(0.05, min(0.4, rel_size)))
    ratio = min(target/logo.width, target/logo.height)
    new_size = (int(logo.width*ratio), int(logo.height*ratio))
    logo = logo.resize(new_size, Image.LANCZOS)
    bg = Image.new("RGBA", new_size, (255,255,255,230))
    x = (qr_img.width - new_size[0])//2
    y = (qr_img.height - new_size[1])//2
    qr_img = qr_img.convert("RGBA")
    qr_img.paste(bg, (x, y), bg)
    qr_img.paste(logo, (x, y), logo)
    return qr_img.convert("RGB")

def make_qr(text: str, out: Path, size: int=10, border: int=4, ec: str="M", color: str="black", bg: str="white", svg: bool=False, logo: Optional[str]=None, logo_size: float=0.2, label: Optional[str]=None) -> Path:
    if svg:
        import qrcode.image.svg as svg_module
        factory = svg_module.SvgPathImage
        img = qrcode.make(data=text, image_factory=factory, error_correction=ec_map(ec), box_size=size, border=border)
        out.parent.mkdir(parents=True, exist_ok=True)
        img.save(out); return out
    qr = qrcode.QRCode(version=None, error_correction=ec_map(ec), box_size=size, border=border)
    qr.add_data(text); qr.make(fit=True)
    img = qr.make_image(fill_color=color, back_color=bg).convert("RGB")
    if logo: img = overlay_logo(img, logo, logo_size)
    if label: img = add_label(img, label)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, format="PNG"); return out

def run_batch(csv_path: Path, outdir: Path, color: str, bg: str, ec: str, size: int, border: int, svg: bool, logo: Optional[str], logo_size: float):
    import csv
    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=1):
            text = row.get("text", "").strip()
            name = row.get("filename", f"qr_{i}").strip()
            label = (row.get("label") or "").strip() or None
            c = (row.get("color") or color).strip()
            b = (row.get("bg") or bg).strip()
            ext = ".svg" if svg else ".png"
            out = outdir / (name + ext if not name.lower().endswith(ext) else name)
            path = make_qr(text, out, size=size, border=border, ec=ec, color=c, bg=b, svg=svg, logo=logo, logo_size=logo_size, label=label)
            print("Saved:", path)

def main():
    import argparse
    p = argparse.ArgumentParser(description="QR Code Maker (PNG/SVG, logo, label, batch)")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--text", type=str)
    g.add_argument("--batch-csv", type=str)
    p.add_argument("--out", type=str)
    p.add_argument("--outdir", type=str, default="output")
    p.add_argument("--size", type=int, default=10)
    p.add_argument("--border", type=int, default=4)
    p.add_argument("--ec", type=str, default="M", choices=["L","M","Q","H"])
    p.add_argument("--color", type=str, default="black")
    p.add_argument("--bg", type=str, default="white")
    p.add_argument("--svg", action="store_true")
    p.add_argument("--logo", type=str)
    p.add_argument("--logo-size", type=float, default=0.2)
    p.add_argument("--label", type=str)
    args = p.parse_args()
    outdir = Path(args.outdir)
    if args.batch_csv:
        run_batch(Path(args.batch_csv), outdir, args.color, args.bg, args.ec, args.size, args.border, args.svg, args.logo, args.logo_size)
        return
    out = Path(args.out) if args.out else outdir / ("qr.png" if not args.svg else "qr.svg")
    saved = make_qr(args.text, out, size=args.size, border=args.border, ec=args.ec, color=args.color, bg=args.bg, svg=args.svg, logo=args.logo, logo_size=args.logo_size, label=args.label)
    print("Saved:", saved)

if __name__ == "__main__":
    main()
