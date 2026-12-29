import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from chemins import *
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from enseignes import *
V = RACINE + "ville/"
im = Image.open(V + "pub1.jpg").convert("RGB").resize((1920, 1080), Image.LANCZOS); d = ImageDraw.Draw(im); C = (255, 246, 226)
ligne(d, "雨の日は、", "noto-sans-jp-900", 96, 170, 830, 330, C); ligne(d, "音楽を。", "noto-sans-jp-900", 96, 350, 760, 540, C); d.rectangle((104, 600, 240, 608), fill=C); ligne(d, "AMAOTO RADIO", "noto-sans-jp-900", 104, 640, 620, 716, C); ligne(d, "24時間放送中", "noto-sans-jp-700", 104, 730, 520, 800, C); im.save(OUT + "ecran_radio.png")
im = Image.open(V + "pub2.jpg").convert("RGB").resize((1920, 1080), Image.LANCZOS); d = ImageDraw.Draw(im); C = (240, 252, 250); ligne(d, "深夜", "noto-serif-jp-900", 1060, 170, 1800, 520, C); ligne(d, "テープ", "noto-serif-jp-900", 1060, 540, 1800, 780, C); ligne(d, "MIDNIGHT TAPES", "noto-sans-jp-700", 1070, 840, 1790, 920, C); im.save(OUT + "ecran_tape.png")
