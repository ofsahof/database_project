"""
Chen notasyonunda AnimeDB ER diyagramini draw.io (diagrams.net) XML
formatinda uretir.

Kullanim:
    python scripts/generate_chen_drawio.py

Cikti:
    docs/er-diagram-chen.drawio

Aciklama:
    - Chen notasyonuna uygun semboller:
        * Dikdortgen            -> Varlik (Entity)
        * Cift cizgili dikd.    -> Zayif Varlik (Weak Entity)  (shape=ext;double=1)
        * Elmas (rhombus)       -> Iliski (Relationship)
        * Kalin kenarli elmas   -> Tanimlayici iliski (identifying rel.)
        * Elips                 -> Nitelik (Attribute)
        * <u>metin</u>          -> Birincil anahtar (PK)
        * <u><i>metin</i></u>   -> Kismi (zayif varlik) anahtari
        * Kesikli elips         -> Turetilmis nitelik (derived)
        * Cift cizgili elips    -> Cok degerli nitelik (multivalued)
    - Kardinalite (1/N/M/0..1) iliski cizgileri uzerinde etiket olarak yer alir.

Dosya acma:
    docs/er-diagram-chen.drawio dosyasini https://app.diagrams.net
    adresinde "Open Existing Diagram" ile acin (veya Cursor/VS Code
    icinde "Draw.io Integration" eklentisi ile dogrudan acilir).
"""
from __future__ import annotations

import html
import pathlib

# ---------------------------------------------------------------------
# Yardimcilar
# ---------------------------------------------------------------------
class Doc:
    def __init__(self) -> None:
        self._next_id = 10
        self.cells: list[str] = []

    def nid(self) -> str:
        self._next_id += 1
        return f"c{self._next_id}"

    def add(self, xml: str) -> None:
        self.cells.append(xml)


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def rect(doc: Doc, cx: float, cy: float, w: float, h: float, label: str,
         *, weak: bool = False, fill: str = "#dae8fc", stroke: str = "#4a72b8",
         font: int = 14) -> str:
    cid = doc.nid()
    parts = [
        "rounded=0",
        "whiteSpace=wrap",
        "html=1",
        f"fillColor={fill}",
        f"strokeColor={stroke}",
        "strokeWidth=2",
        f"fontSize={font}",
        "fontStyle=1",
        "align=center",
        "verticalAlign=middle",
    ]
    if weak:
        parts.insert(0, "shape=ext")
        parts.insert(1, "double=1")
    style = ";".join(parts) + ";"
    x = cx - w / 2
    y = cy - h / 2
    doc.add(
        f'<mxCell id="{cid}" value="{esc(label)}" style="{style}" '
        f'vertex="1" parent="1">'
        f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />'
        f'</mxCell>'
    )
    return cid


def diamond(doc: Doc, cx: float, cy: float, w: float, h: float, label: str,
            *, identifying: bool = False, fill: str = "#d5e8d4",
            stroke: str = "#5a9b3f", font: int = 12) -> str:
    cid = doc.nid()
    sw = 4 if identifying else 2
    style = (
        f"rhombus;whiteSpace=wrap;html=1;fillColor={fill};"
        f"strokeColor={stroke};strokeWidth={sw};fontSize={font};fontStyle=1;"
        "align=center;verticalAlign=middle;"
    )
    x = cx - w / 2
    y = cy - h / 2
    doc.add(
        f'<mxCell id="{cid}" value="{esc(label)}" style="{style}" '
        f'vertex="1" parent="1">'
        f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />'
        f'</mxCell>'
    )
    return cid


def ellipse(doc: Doc, cx: float, cy: float, w: float, h: float, label: str,
            *, pk: bool = False, partial: bool = False,
            derived: bool = False, multival: bool = False,
            font: int = 11) -> str:
    cid = doc.nid()
    base = "shape=doubleEllipse" if multival else "ellipse"
    dashed = ";dashed=1" if derived else ""
    style = (
        f"{base};whiteSpace=wrap;html=1;fillColor=#ffffff;"
        f"strokeColor=#1f2937;strokeWidth=1.5;fontSize={font}"
        f"{dashed};align=center;verticalAlign=middle;"
    )
    # Once HTML iceriği (ham) kur, sonra attribute icin TEK seferde escape et.
    # Boylece draw.io attribute'u okurken &lt;u&gt;...&lt;/u&gt; seklinde gorur
    # ve kendi HTML render asamasinda <u>...</u> tagine geri cevirir.
    if pk:
        raw = f"<u>{label}</u>"
    elif partial:
        raw = f"<u><i>{label}</i></u>"
    else:
        raw = label
    content = esc(raw)
    x = cx - w / 2
    y = cy - h / 2
    doc.add(
        f'<mxCell id="{cid}" value="{content}" style="{style}" '
        f'vertex="1" parent="1">'
        f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />'
        f'</mxCell>'
    )
    return cid


def line(doc: Doc, src: str, tgt: str, label: str = "",
         *, identifying: bool = False, orthogonal: bool = False) -> str:
    cid = doc.nid()
    sw = 3 if identifying else 1.5
    edge_style = "orthogonalEdgeStyle" if orthogonal else "none"
    style = (
        f"endArrow=none;html=1;rounded=0;strokeColor=#333333;"
        f"strokeWidth={sw};fontSize=12;edgeStyle={edge_style};"
    )
    doc.add(
        f'<mxCell id="{cid}" style="{style}" edge="1" parent="1" '
        f'source="{src}" target="{tgt}">'
        f'<mxGeometry relative="1" as="geometry" />'
        f'</mxCell>'
    )
    if label:
        lid = doc.nid()
        lstyle = (
            "edgeLabel;html=1;align=center;verticalAlign=middle;resizable=0;"
            "points=[];fontSize=13;fontStyle=1;"
            "labelBackgroundColor=#ffffff;"
        )
        doc.add(
            f'<mxCell id="{lid}" value="{esc(label)}" style="{lstyle}" '
            f'vertex="1" connectable="0" parent="{cid}">'
            f'<mxGeometry x="-0.3" relative="1" as="geometry">'
            f'<mxPoint as="offset" /></mxGeometry></mxCell>'
        )
    return cid


def title_box(doc: Doc, cx: float, cy: float, w: float, h: float,
              text: str, *, fill: str = "#1f2937", fc: str = "#ffffff",
              font: int = 16) -> str:
    cid = doc.nid()
    style = (
        f"rounded=1;whiteSpace=wrap;html=1;fillColor={fill};"
        f"strokeColor={fill};fontColor={fc};fontSize={font};fontStyle=1;"
        "align=center;verticalAlign=middle;arcSize=10;"
    )
    x = cx - w / 2
    y = cy - h / 2
    doc.add(
        f'<mxCell id="{cid}" value="{esc(text)}" style="{style}" '
        f'vertex="1" parent="1">'
        f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />'
        f'</mxCell>'
    )
    return cid


def legend(doc: Doc, x: float, y: float) -> None:
    """Sag alt koseye Chen notasyonu aciklama kutusu koyar."""
    # Baslik
    title_box(doc, x + 150, y, 300, 30, "Chen Notasyonu – Açıklama", font=13)

    # Legend uyeleri
    # 1) Varlik
    rect(doc, x + 70, y + 55, 100, 35, "Varlık")
    # 2) Zayif varlik
    rect(doc, x + 230, y + 55, 120, 35, "Zayıf Varlık", weak=True,
         fill="#fff2cc", stroke="#a88838")
    # 3) Iliski
    diamond(doc, x + 70, y + 115, 110, 45, "İlişki")
    # 4) Tanimlayici iliski
    diamond(doc, x + 230, y + 115, 130, 50, "Tanımlayıcı", identifying=True)
    # 5) Nitelik
    ellipse(doc, x + 70, y + 175, 90, 35, "Nitelik")
    # 6) PK
    ellipse(doc, x + 170, y + 175, 90, 35, "id", pk=True)
    # 7) Partial key
    ellipse(doc, x + 270, y + 175, 90, 35, "ep_no", partial=True)
    # 8) Derived
    ellipse(doc, x + 70, y + 225, 100, 35, "türetilmiş", derived=True)
    # 9) Multival
    ellipse(doc, x + 200, y + 225, 110, 35, "çok-değerli", multival=True)

    # Yazili aciklamalar
    note_id = doc.nid()
    note_style = (
        "text;html=1;fontSize=11;align=left;verticalAlign=top;"
        "spacing=6;fillColor=#f8fafc;strokeColor=#cbd5e1;"
    )
    note = (
        "• Dikdörtgen → Varlık (Entity)&#10;"
        "• Çift çizgili dikdörtgen → Zayıf Varlık&#10;"
        "• Eşkenar dörtgen → İlişki&#10;"
        "• Kalın kenarlı elmas → Tanımlayıcı ilişki&#10;"
        "• Elips → Nitelik; altı çizili = PK&#10;"
        "• Kesikli elips → Türetilmiş nitelik&#10;"
        "• Çift elips → Çok-değerli nitelik&#10;"
        "• Kenar etiketleri (1/N/M/0..1) kardinaliteyi gösterir."
    )
    doc.add(
        f'<mxCell id="{note_id}" value="{note}" style="{note_style}" '
        f'vertex="1" parent="1">'
        f'<mxGeometry x="{x}" y="{y + 265}" width="310" height="130" as="geometry" />'
        f'</mxCell>'
    )


# ---------------------------------------------------------------------
# Diyagram insasi
# ---------------------------------------------------------------------
d = Doc()

# Baslik
title_box(d, 1700, 40, 1400, 40,
          "AnimeDB — Chen Notasyonu Varlık-İlişki Diyagramı")

# ========= OPERASYONEL GRUP (üst şerit) =========
# INGEST_RUN  --CONTAINS-->  INGEST_RUN_ITEM  --AFFECTS-->  ANIME (dikey bağlantı)
E_INGEST = rect(d, 200, 150, 180, 60, "INGEST_RUN", fill="#e1d5e7", stroke="#9673a6")
R_CONTAINS = diamond(d, 500, 180, 140, 60, "CONTAINS")
E_ITEM = rect(d, 800, 150, 200, 60, "INGEST_RUN_ITEM", fill="#e1d5e7", stroke="#9673a6")
R_AFFECTS = diamond(d, 1100, 180, 140, 60, "AFFECTS")
# E_AUDIT sağda
E_AUDIT = rect(d, 3000, 150, 200, 60, "ADMIN_AUDIT_LOG", fill="#e1d5e7", stroke="#9673a6")
R_PERFORM = diamond(d, 2780, 180, 160, 60, "PERFORMED_BY")

# INGEST_RUN nitelikleri
a = ellipse(d, 110, 80, 50, 35, "id", pk=True);              line(d, a, E_INGEST)
a = ellipse(d, 220, 70, 120, 35, "source_name");             line(d, a, E_INGEST)
a = ellipse(d, 340, 110, 80, 35, "status");                  line(d, a, E_INGEST)

# INGEST_RUN_ITEM nitelikleri
a = ellipse(d, 710, 80, 50, 35, "id", pk=True);              line(d, a, E_ITEM)
a = ellipse(d, 820, 70, 120, 35, "action_type");             line(d, a, E_ITEM)
a = ellipse(d, 960, 110, 90, 35, "message");                 line(d, a, E_ITEM)

# ADMIN_AUDIT_LOG nitelikleri
a = ellipse(d, 2920, 80, 50, 35, "id", pk=True);             line(d, a, E_AUDIT)
a = ellipse(d, 3020, 70, 120, 35, "entity_name");            line(d, a, E_AUDIT)
a = ellipse(d, 3150, 90, 120, 35, "action_type");            line(d, a, E_AUDIT)
a = ellipse(d, 3180, 140, 90, 35, "old_data");               line(d, a, E_AUDIT)
a = ellipse(d, 3180, 180, 90, 35, "new_data");               line(d, a, E_AUDIT)

# Operasyonel kenarlar
line(d, E_INGEST, R_CONTAINS, "1")
line(d, R_CONTAINS, E_ITEM, "N")
line(d, E_ITEM, R_AFFECTS, "N")
line(d, E_AUDIT, R_PERFORM, "N")

# ========= ANA (KONSEPTÜEL) GRUP =========

# Sol: ROLE -- HAS_ROLE -- USER
E_ROLE = rect(d, 150, 700, 150, 60, "ROLE")
R_HASROLE = diamond(d, 400, 730, 140, 60, "HAS_ROLE")
E_USER = rect(d, 680, 700, 160, 60, "USER")

# USER ile ANIME arasi etkilesim iliskileri (3 tane)
R_RATES     = diamond(d, 1080, 500, 130, 65, "RATES")
R_REVIEWS   = diamond(d, 1080, 700, 130, 65, "REVIEWS")
R_WATCHLIST = diamond(d, 1080, 900, 140, 65, "IN_WATCHLIST")

# Merkez: ANIME
E_ANIME = rect(d, 1500, 700, 200, 85, "ANIME")

# Sag: Icerik iliskileri
R_PRODUCED = diamond(d, 1900, 500, 150, 65, "PRODUCED_BY")
R_HASGENRE = diamond(d, 1900, 700, 140, 65, "HAS_GENRE")
R_AIREDIN  = diamond(d, 1900, 900, 140, 65, "AIRED_IN")

E_STUDIO = rect(d, 2250, 500, 160, 60, "STUDIO")
E_GENRE  = rect(d, 2250, 700, 160, 60, "GENRE")
E_SEASON = rect(d, 2250, 900, 160, 60, "SEASON")

# Asagi: EPISODE (zayif) ve tanimlayici iliski + WATCHED
R_HASEP = diamond(d, 1500, 1120, 160, 75, "HAS_EPISODE", identifying=True)
E_EPISODE = rect(d, 1500, 1290, 200, 65, "EPISODE",
                 weak=True, fill="#fff2cc", stroke="#a88838")
R_WATCHED = diamond(d, 1080, 1290, 140, 65, "WATCHED")

# ========= ANA GRUP KENARLARI =========
# ROLE -- HAS_ROLE -- USER
line(d, E_ROLE, R_HASROLE, "N")
line(d, R_HASROLE, E_USER, "M")

# USER -- RATES/REVIEWS/WATCHLIST -- ANIME
line(d, E_USER, R_RATES, "1")
line(d, R_RATES, E_ANIME, "N")
line(d, E_USER, R_REVIEWS, "1")
line(d, R_REVIEWS, E_ANIME, "N")
line(d, E_USER, R_WATCHLIST, "1")
line(d, R_WATCHLIST, E_ANIME, "N")

# ANIME -- content relationships -- STUDIO/GENRE/SEASON
line(d, E_ANIME, R_PRODUCED, "N")
line(d, R_PRODUCED, E_STUDIO, "M")
line(d, E_ANIME, R_HASGENRE, "N")
line(d, R_HASGENRE, E_GENRE, "M")
line(d, E_ANIME, R_AIREDIN, "N")
line(d, R_AIREDIN, E_SEASON, "M")

# ANIME = HAS_EPISODE = EPISODE (identifying, double lines)
line(d, E_ANIME, R_HASEP, "1", identifying=True)
line(d, R_HASEP, E_EPISODE, "N", identifying=True)

# USER -- WATCHED -- EPISODE
line(d, E_USER, R_WATCHED, "1", orthogonal=True)
line(d, R_WATCHED, E_EPISODE, "N")

# Operasyonel uzun kenarlar (AFFECTS -> ANIME, PERFORMED_BY -> USER)
line(d, R_AFFECTS, E_ANIME, "0..1", orthogonal=True)
line(d, R_PERFORM, E_USER, "1", orthogonal=True)

# ========= NITELIKLER =========
# ROLE (150, 700)
a = ellipse(d, 60, 620, 50, 35, "id", pk=True);              line(d, a, E_ROLE)
a = ellipse(d, 170, 600, 70, 35, "code");                    line(d, a, E_ROLE)
a = ellipse(d, 130, 820, 70, 35, "name");                    line(d, a, E_ROLE)

# USER (680, 700)
a = ellipse(d, 580, 620, 50, 35, "id", pk=True);             line(d, a, E_USER)
a = ellipse(d, 680, 590, 110, 35, "username");               line(d, a, E_USER)
a = ellipse(d, 800, 620, 80, 35, "email");                   line(d, a, E_USER)
a = ellipse(d, 610, 820, 80, 35, "country");                 line(d, a, E_USER)
a = ellipse(d, 730, 820, 90, 35, "is_active");               line(d, a, E_USER)
a = ellipse(d, 850, 820, 100, 35, "created_at");             line(d, a, E_USER)

# ANIME (1500, 700) — birden fazla nitelik, yukari ve asagi dagit
a = ellipse(d, 1380, 600, 50, 35, "id", pk=True);            line(d, a, E_ANIME)
a = ellipse(d, 1470, 580, 80, 35, "mal_id");                 line(d, a, E_ANIME)
a = ellipse(d, 1560, 590, 70, 35, "title");                  line(d, a, E_ANIME)
a = ellipse(d, 1650, 610, 130, 35, "title_english");         line(d, a, E_ANIME)
a = ellipse(d, 1380, 810, 60, 35, "year");                   line(d, a, E_ANIME)
a = ellipse(d, 1460, 820, 70, 35, "score");                  line(d, a, E_ANIME)
a = ellipse(d, 1560, 820, 140, 40, "avg_user_rating", derived=True); line(d, a, E_ANIME)
a = ellipse(d, 1720, 820, 140, 40, "reviews_count", derived=True);   line(d, a, E_ANIME)
a = ellipse(d, 1620, 880, 90, 35, "is_active");              line(d, a, E_ANIME)
a = ellipse(d, 1480, 880, 80, 35, "status");                 line(d, a, E_ANIME)

# STUDIO (2250, 500)
a = ellipse(d, 2400, 430, 50, 35, "id", pk=True);            line(d, a, E_STUDIO)
a = ellipse(d, 2430, 500, 80, 35, "name");                   line(d, a, E_STUDIO)
a = ellipse(d, 2430, 560, 80, 35, "country");                line(d, a, E_STUDIO)

# GENRE (2250, 700)
a = ellipse(d, 2430, 680, 50, 35, "id", pk=True);            line(d, a, E_GENRE)
a = ellipse(d, 2430, 730, 80, 35, "name");                   line(d, a, E_GENRE)

# SEASON (2250, 900)
a = ellipse(d, 2400, 830, 50, 35, "id", pk=True);            line(d, a, E_SEASON)
a = ellipse(d, 2430, 890, 60, 35, "year");                   line(d, a, E_SEASON)
a = ellipse(d, 2450, 950, 120, 35, "season_name");           line(d, a, E_SEASON)

# EPISODE (zayif, 1500, 1290) — id tam PK ama episode_no partial key
a = ellipse(d, 1380, 1370, 50, 35, "id", pk=True);           line(d, a, E_EPISODE)
a = ellipse(d, 1500, 1390, 110, 35, "episode_no", partial=True); line(d, a, E_EPISODE)
a = ellipse(d, 1620, 1370, 70, 35, "title");                 line(d, a, E_EPISODE)
a = ellipse(d, 1720, 1340, 130, 35, "duration_min");         line(d, a, E_EPISODE)
a = ellipse(d, 1720, 1290, 80, 35, "aired_at");              line(d, a, E_EPISODE)

# ========= ILISKI NITELIKLERI =========
# RATES -> score, rated_at
a = ellipse(d, 980, 430, 70, 35, "score");                   line(d, a, R_RATES)
a = ellipse(d, 1180, 430, 90, 35, "rated_at");               line(d, a, R_RATES)

# REVIEWS -> review_text, spoiler_flag
a = ellipse(d, 980, 630, 100, 35, "review_text");            line(d, a, R_REVIEWS)
a = ellipse(d, 1180, 630, 100, 35, "spoiler_flag");          line(d, a, R_REVIEWS)

# IN_WATCHLIST -> state, priority
a = ellipse(d, 980, 830, 70, 35, "state");                   line(d, a, R_WATCHLIST)
a = ellipse(d, 1180, 830, 80, 35, "priority");               line(d, a, R_WATCHLIST)

# WATCHED -> watched_at, progress_sec
a = ellipse(d, 980, 1220, 100, 35, "watched_at");            line(d, a, R_WATCHED)
a = ellipse(d, 1180, 1220, 110, 35, "progress_sec");         line(d, a, R_WATCHED)

# ========= LEGEND =========
legend(d, 2600, 1100)

# ---------------------------------------------------------------------
# XML ciktisini olustur
# ---------------------------------------------------------------------
root_cells = "\n        ".join(d.cells)
xml_output = f"""<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="app.diagrams.net" agent="animedb-chen-generator" version="24.0.0" type="device">
  <diagram name="Chen-ER" id="chen-er-1">
    <mxGraphModel dx="2000" dy="1400" grid="1" gridSize="10" guides="1"
                  tooltips="1" connect="1" arrows="1" fold="1" page="1"
                  pageScale="1" pageWidth="3400" pageHeight="1600"
                  math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        {root_cells}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
"""

out = pathlib.Path(__file__).resolve().parent.parent / "docs" / "er-diagram-chen.drawio"
out.write_text(xml_output, encoding="utf-8")
print(f"[OK] {out} yazildi ({len(xml_output):,} byte, {len(d.cells)} cell)")
