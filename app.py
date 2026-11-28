import streamlit as st
import pandas as pd
from html import escape

from src.database import init_db, save_patient, get_patients
from src.model_inference import predict_albuminuria_risk
from src.diet_recommendation import generate_diet_recommendation, assess_clinical_markers
from src.food_database import get_food_database
from src.pdf_report import create_assessment_pdf

st.set_page_config(
    page_title="Pre-CKD AI | Nutrition Dashboard",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===================== DESIGN SYSTEM (NutriFlow-inspired) =====================

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@500;700;800&family=DM+Sans:wght@400;500;700&family=Caveat:wght@600;700&display=swap');

:root{
    --ink:#1F3A2E;
    --mut:#6B7F72;
    --card:#FFFFFF;
    --bar:#E6EBE1;
    --dk:#3F8A64;
    --g:#4E9A74;
    --tint:#E3F0E7;
    --line:#ECE8DB;
    --paper:#F8F6EF;
    --sh:0 10px 30px rgba(70,90,60,.08)
}

html,body,[class*="css"]{
    font-family:'DM Sans',sans-serif
}

.stApp{
    background:linear-gradient(135deg,#F4F2E9 0%,#E9F0E6 55%,#DCE8DB 100%);
    color:var(--ink)
}

header[data-testid="stHeader"]{
    background:transparent
}

.block-container{
    max-width:1400px;
    padding:1.6rem 1.8rem 2rem
}

/* ---------- Sidebar ---------- */

[data-testid="stSidebar"]{
    background:linear-gradient(170deg,#2E6B62 0%,#3F9C88 60%,#52C4A9 100%);
    border-radius:0 28px 28px 0;
    box-shadow:6px 0 30px rgba(46,107,98,.25)
}

[data-testid="stSidebar"] *{
    color:#fff
}

[data-testid="stSidebar"] [role="radiogroup"]{
    gap:6px
}

[data-testid="stSidebar"] [role="radiogroup"] label{
    padding:12px 14px;
    border-radius:14px;
    width:100%;
    transition:background .15s
}

[data-testid="stSidebar"] [role="radiogroup"] label>div:first-child{
    display:none
}

[data-testid="stSidebar"] label[data-baseweb="radio"]>div:first-child{
    display:none
}

[data-testid="stSidebar"] label[data-baseweb="radio"]>span:first-child{
    display:none
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover{
    background:rgba(255,255,255,.12)
}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){
    background:rgba(255,255,255,.22);
    font-weight:700
}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p{
    color:#fff
}

[data-testid="stSidebar"] hr{
    border-color:rgba(255,255,255,.25)
}

.brand{
    display:flex;
    align-items:center;
    gap:10px;
    margin:6px 0 22px
}

.brand b{
    font-family:'Manrope';
    font-size:19px;
    font-weight:800;
    color:#fff
}

.brand i{
    width:38px;
    height:38px;
    border-radius:12px;
    background:#fff;
    display:flex;
    align-items:center;
    justify-content:center
}

.sidecard{
    background:rgba(255,255,255,.16);
    border-radius:20px;
    padding:16px;
    font-size:12px;
    line-height:1.7;
    color:#fff
}

.sidecard b{
    font-family:'Manrope';
    font-size:14px;
    display:block;
    margin-bottom:4px
}

/* ---------- Cards ---------- */

.card{
    background:var(--card);
    border:1px solid var(--line);
    border-radius:26px;
    padding:22px;
    margin-bottom:16px;
    box-shadow:var(--sh)
}

.head{
    display:flex;
    justify-content:space-between;
    align-items:center;
    gap:12px;
    flex-wrap:wrap
}

.h{
    font-family:'Manrope',sans-serif;
    font-weight:800;
    letter-spacing:-.4px;
    color:var(--ink)
}

.mut{
    color:var(--mut);
    font-size:12px;
    line-height:1.6
}

.sec{
    font-family:'Manrope';
    font-weight:800;
    font-size:20px;
    margin:26px 0 12px;
    color:var(--ink)
}

.kpi{
    background:var(--card);
    border:1px solid var(--line);
    border-radius:24px;
    padding:18px 20px;
    margin-bottom:16px;
    box-shadow:var(--sh)
}

.kpi .top{
    display:flex;
    justify-content:space-between;
    align-items:center
}

.kpi .v{
    font-family:'Manrope';
    font-weight:800;
    font-size:28px;
    margin-top:10px;
    overflow-wrap:anywhere
}

.chip{
    width:36px;
    height:36px;
    border-radius:12px;
    background:var(--tint);
    display:flex;
    align-items:center;
    justify-content:center;
    flex:none
}

.ring{
    border-radius:50%;
    display:flex;
    align-items:center;
    justify-content:center
}

.bar{
    height:8px;
    border-radius:4px;
    background:var(--bar)
}

.bar i{
    display:block;
    height:8px;
    border-radius:4px;
    background:var(--g)
}

.pill{
    display:inline-block;
    font-size:11px;
    font-weight:700;
    padding:4px 12px;
    border-radius:20px;
    background:var(--tint);
    color:#2F7A57
}

.pill.w{
    background:#FCEFC7;
    color:#7A4B00
}

.row{
    background:var(--paper);
    border:1px solid var(--line);
    border-radius:16px;
    padding:12px 14px;
    margin-bottom:10px;
    font-size:13px;
    display:flex;
    justify-content:space-between;
    gap:10px
}

.foot{
    text-align:center;
    color:var(--mut);
    font-size:11px;
    line-height:1.9;
    padding:22px 0 6px
}

/* ---------- Meal board (weekly-planner style rows) ---------- */

.board{
    background:var(--card);
    border:1px solid var(--line);
    border-radius:28px;
    padding:22px;
    margin-bottom:16px;
    box-shadow:var(--sh)
}

.mrow{
    display:flex;
    gap:14px;
    align-items:stretch;
    padding:12px;
    border-radius:22px;
    margin-bottom:10px
}

.mlab{
    flex:none;
    width:118px;
    display:flex;
    flex-direction:column;
    align-items:center;
    justify-content:center;
    gap:8px;
    background:#fff;
    border-radius:18px;
    padding:12px 6px;
    box-shadow:0 4px 12px rgba(70,90,60,.07);
    font-family:'Manrope';
    font-weight:800;
    font-size:12.5px;
    text-align:center
}

.mitems{
    display:flex;
    flex-wrap:wrap;
    gap:10px;
    align-items:center;
    flex:1
}

.bowl{
    display:flex;
    align-items:center;
    gap:10px;
    background:#fff;
    border-radius:20px;
    padding:8px 16px 8px 8px;
    box-shadow:0 4px 12px rgba(70,90,60,.09);
    font-size:12.5px;
    line-height:1.35
}

.bowl .ic{
    width:38px;
    height:38px;
    border-radius:50%;
    display:flex;
    align-items:center;
    justify-content:center;
    flex:none
}

.bowl b{
    display:block;
    font-weight:700;
    color:var(--ink)
}

.bowl span{
    color:var(--mut);
    font-size:11.5px
}

.slot{
    width:46px;
    height:46px;
    border-radius:16px;
    border:1.5px dashed #BBD3C2;
    display:flex;
    align-items:center;
    justify-content:center;
    color:#8FB39C;
    font-size:18px
}

/* ---------- Notebook note ---------- */

.note{
    background-color:#FFFDF5;
    background-image:repeating-linear-gradient(
        transparent 0,
        transparent 31px,
        #E9E2CC 31px,
        #E9E2CC 32px
    );
    border:1px solid #EADFC4;
    border-radius:10px 24px 24px 10px;
    padding:18px 22px 18px 58px;
    position:relative;
    margin-bottom:16px;
    box-shadow:var(--sh)
}

.note::before{
    content:"";
    position:absolute;
    left:34px;
    top:0;
    bottom:0;
    border-left:2px solid #F0B8B0
}

.note .nt{
    font-family:'Caveat',cursive;
    font-size:28px;
    font-weight:700;
    line-height:32px;
    color:var(--ink)
}

.note .nl{
    font-size:13px;
    line-height:32px;
    color:var(--ink)
}

.note .ck{
    color:var(--g);
    font-weight:800;
    margin-right:8px
}

/* ---------- Controls ---------- */

.stButton>button,
.stFormSubmitButton>button,
.stDownloadButton>button{
    background:var(--dk);
    color:#fff;
    border:0;
    border-radius:24px;
    min-height:46px;
    font-weight:700;
    box-shadow:0 6px 16px rgba(63,138,100,.28)
}

.stButton>button:hover,
.stFormSubmitButton>button:hover,
.stDownloadButton>button:hover{
    background:var(--g);
    color:#fff;
    border:0
}

[data-testid="stForm"]{
    background:var(--card);
    border:1px solid var(--line);
    border-radius:26px;
    padding:24px;
    box-shadow:var(--sh)
}

[data-testid="stExpander"]{
    background:var(--card);
    border:1px solid var(--line);
    border-radius:18px
}

[data-testid="stDataFrame"]{
    border-radius:16px;
    overflow:hidden
}

div[data-testid="stAlert"]{
    border-radius:16px
}

div[data-baseweb="input"],
div[data-baseweb="select"]>div{
    border-radius:14px
}

@media(max-width:768px){
    .kpi .v{
        font-size:23px
    }

    .mrow{
        flex-direction:column
    }

    .mlab{
        width:auto;
        flex-direction:row;
        justify-content:flex-start;
        padding:10px 14px
    }
}
</style>
""")

# ===================== UI HELPERS =====================

ICONS = {
    "bmi": "M5 20h14M12 4v16M6 8h12",
    "cal": "M12 3c1 4 5 5 5 10a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 2 1 2 0-3 1-5 2-8z",
    "protein": "M6 9v6M18 9v6M3 11v2M21 11v2M6 12h12",
    "drop": "M12 3s6 6 6 11a6 6 0 0 1-12 0c0-5 6-11 6-11z",
    "user": "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21a8 8 0 0 1 16 0",
    "db": "M4 6c0-1.5 3.6-3 8-3s8 1.5 8 3-3.6 3-8 3-8-1.5-8-3zM4 6v12c0 1.5 3.6 3 8 3s8-1.5 8-3V6",
    "chart": "M4 20V10M10 20V4M16 20v-8M22 20H2",
    "plus": "M12 5v14M5 12h14",
    "leaf": "M5 19c0-8 5-13 14-14 0 9-5 14-13 14M5 19c3-5 6-8 10-10",
    "bowl": "M3 12h18a9 9 0 0 1-18 0zM8 8c0-2 2-2 2-4M13 8c0-2 2-2 2-4",
    "m_breakfast": "M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 2v3M12 19v3M2 12h3M19 12h3",
    "m_lunch": "M3 12h18a9 9 0 0 1-18 0zM8 8c0-2 2-2 2-4M13 8c0-2 2-2 2-4",
    "m_snack": "M12 8c-4-3-8 0-7 5s4 8 7 6c3 2 6-1 7-6s-3-8-7-5zM12 8c0-2 1-4 3-5",
    "m_dinner": "M20 14A8 8 0 1 1 10 4a6 6 0 0 0 10 10z",
}


def svg(name, size=18, color="#fff"):
    key = name if name in ICONS else "plus"
    return (
        f'<span class="ico i-{key}" '
        f'style="width:{size}px;height:{size}px;color:{color}"></span>'
    )


def _icon_css():
    css = (
        ".ico{display:inline-block;flex:none;background:currentColor;"
        "-webkit-mask:var(--ic) center/contain no-repeat;"
        "mask:var(--ic) center/contain no-repeat}"
    )

    for name, path in ICONS.items():
        uri = (
            "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' "
            "viewBox='0 0 24 24' fill='none' stroke='black' "
            "stroke-width='2' stroke-linecap='round' "
            "stroke-linejoin='round'%3E%3Cpath d='"
            + path
            + "'/%3E%3C/svg%3E"
        )

        css += ".i-" + name + '{--ic:url("' + uri + '")}'

    return css


st.html("<style>" + _icon_css() + "</style>")


def safe_float(value, default=0):
    try:
        result = float(value)
        return default if pd.isna(result) else result
    except (TypeError, ValueError):
        return default


def pct_value(value):
    value = safe_float(value)
    return value * 100 if value <= 1 else value


def section(title, subtitle=""):
    st.html(
        f'<div class="sec">{escape(str(title))}</div>'
        + (
            f'<div class="mut" style="margin:-6px 0 12px">'
            f'{escape(subtitle)}</div>'
            if subtitle else ""
        )
    )


def page_header(title, subtitle):
    st.html(
        f'<div class="card head"><div>'
        f'<div class="h" style="font-size:26px">{escape(str(title))}</div>'
        f'<div class="mut" style="font-size:13px;margin-top:2px">'
        f'{escape(str(subtitle))}</div></div>'
        f'<span class="pill">Research prototype</span></div>'
    )


def kpi(label, value, note="", icon="plus"):
    st.html(
        f'<div class="kpi"><div class="top">'
        f'<span class="mut" style="font-weight:700">{escape(str(label))}</span>'
        f'<span class="chip">{svg(icon, 18, "#3F8A64")}</span></div>'
        f'<div class="v">{escape(str(value))}</div>'
        f'<div class="mut">{escape(str(note))}</div></div>'
    )


def info_card(label, value, note=""):
    st.html(
        f'<div class="card">'
        f'<div class="mut" style="font-weight:700;text-transform:uppercase;'
        f'letter-spacing:.5px">{escape(str(label))}</div>'
        f'<div class="h" style="font-size:22px;margin:8px 0 6px">'
        f'{escape(str(value))}</div>'
        f'<div class="mut">{escape(str(note))}</div></div>'
    )


def ring_card(
    title, big, small, percent, color,
    pill_text, pill_warn=False, note=""
):
    percent = max(0, min(100, safe_float(percent)))

    st.html(
        f'<div class="card" style="text-align:center">'
        f'<div class="h" style="font-size:17px;text-align:left">'
        f'{escape(title)}</div>'
        f'<div class="ring" style="width:160px;height:160px;'
        f'margin:18px auto 14px;'
        f'background:conic-gradient({color} 0 {percent:.1f}%,var(--bar) 0)">'
        f'<div class="ring" style="width:120px;height:120px;'
        f'background:var(--card);flex-direction:column">'
        f'<div class="h" style="font-size:26px">{escape(str(big))}</div>'
        f'<div class="mut">{escape(str(small))}</div></div></div>'
        f'<span class="pill{" w" if pill_warn else ""}">'
        f'{escape(str(pill_text))}</span>'
        f'<div class="mut" style="margin-top:10px">{escape(note)}</div></div>'
    )


NUTRIENT_COLORS = {
    "protein_g": "#4E9A74",
    "sodium_mg": "#E6A23C",
    "potassium_mg": "#4C7FB8",
    "phosphorus_mg": "#B5836A"
}


def nutrient_items(totals, nutrition):
    scale = {
        "protein_g": max(safe_float(nutrition.get("protein_max_g")), 1),
        "sodium_mg": 2300,
        "potassium_mg": 3500,
        "phosphorus_mg": 1000
    }

    items = [
        ("Protein", "protein_g", "g"),
        ("Sodium", "sodium_mg", "mg"),
        ("Potassium", "potassium_mg", "mg"),
        ("Phosphorus", "phosphorus_mg", "mg")
    ]

    out = []

    for label, key, unit in items:
        value = safe_float(totals.get(key))
        width = max(0, min(100, value / scale[key] * 100))

        out.append(
            (label, value, unit, width, NUTRIENT_COLORS[key])
        )

    return out


def nutrient_bars(totals, nutrition):
    body = ""

    for label, value, unit, width, color in nutrient_items(
        totals, nutrition
    ):
        body += (
            f'<div style="margin-bottom:16px;font-size:13px">'
            f'<div style="display:flex;justify-content:space-between;'
            f'margin-bottom:6px">'
            f'<span style="display:flex;align-items:center;gap:8px">'
            f'<i style="width:9px;height:9px;border-radius:50%;'
            f'background:{color};display:inline-block"></i>{label}</span>'
            f'<b>{value:,.1f} {unit}</b></div>'
            f'<div class="bar"><i style="width:{width:.0f}%;'
            f'background:{color}"></i></div></div>'
        )

    st.html(
        f'<div class="card">'
        f'<div class="h" style="font-size:17px;margin-bottom:16px">'
        f'Daily nutrients</div>{body}'
        f'<div class="mut">Bars use generic reference values for display only.</div>'
        f'</div>'
    )


def overview_card(meal_cal, target, diff, totals, nutrition):
    percent = max(
        0,
        min(100, (meal_cal / target * 100) if target else 0)
    )

    legend = ""

    for label, value, unit, width, color in nutrient_items(
        totals, nutrition
    ):
        legend += (
            f'<div style="margin-bottom:12px;font-size:12.5px">'
            f'<div style="display:flex;justify-content:space-between;'
            f'align-items:center;margin-bottom:5px">'
            f'<span style="display:flex;align-items:center;gap:8px">'
            f'<i style="width:9px;height:9px;border-radius:50%;'
            f'background:{color};display:inline-block"></i>{label}</span>'
            f'<b>{value:,.1f} {unit}</b></div>'
            f'<div class="bar" style="height:6px">'
            f'<i style="width:{width:.0f}%;height:6px;'
            f'background:{color}"></i></div></div>'
        )

    st.html(
        f'<div class="card">'
        f'<div class="h" style="font-size:17px">Today overview</div>'
        f'<div class="mut">Meal plan vs calorie target</div>'
        f'<div class="ring" style="width:160px;height:160px;'
        f'margin:16px auto 12px;'
        f'background:conic-gradient(var(--g) 0 {percent:.1f}%,var(--bar) 0)">'
        f'<div class="ring" style="width:120px;height:120px;'
        f'background:var(--card);flex-direction:column">'
        f'<div class="h" style="font-size:22px">{meal_cal:,.0f}</div>'
        f'<div class="mut">/ {target:,.0f} kcal</div></div></div>'
        f'<div style="text-align:center;margin-bottom:18px">'
        f'<span class="pill">Difference {diff:+.1f} kcal/day</span></div>'
        f'{legend}'
        f'<div class="mut">Bars use generic reference values for display only.</div>'
        f'</div>'
    )


MEAL_STYLES = {
    "Breakfast": ("#FFF1DF", "#6B3E00", "#E6A23C", "m_breakfast"),
    "Lunch": ("#E1F3EB", "#0B4F46", "#299C91", "m_lunch"),
    "Afternoon Snack": ("#E6F0FA", "#16406B", "#4C7FB8", "m_snack"),
    "Dinner": ("#EEEAF9", "#2F2570", "#6C5FB0", "m_dinner")
}


def meal_row_html(title, items, food_database):
    lookup = {
        str(i.get("name", "")).strip().lower(): i
        for i in food_database
    }

    bg, fg, accent, icon_key = MEAL_STYLES.get(
        title,
        ("#E1F3EB", "#0B4F46", "#299C91", "bowl")
    )

    bowls = ""

    if isinstance(items, dict) and items:
        for name, servings in items.items():
            food = lookup.get(str(name).strip().lower())

            if food:
                amount = (
                    f"{safe_float(food.get('serving_g')) * safe_float(servings):.0f} g"
                )
            else:
                amount = f"{servings} serving(s)"

            bowls += (
                f'<div class="bowl">'
                f'<span class="ic" style="background:{accent}22">'
                f'{svg("bowl", 18, accent)}</span>'
                f'<div><b>{escape(str(name))}</b>'
                f'<span>{escape(amount)}</span></div></div>'
            )

        bowls += '<div class="slot">+</div>'

    else:
        bowls = '<span class="mut">No meal items available.</span>'

    return (
        f'<div class="mrow" style="background:{bg};color:{fg}">'
        f'<div class="mlab">'
        f'<span class="chip" style="background:{accent}">'
        f'{svg(icon_key, 18, "#fff")}</span>'
        f'{escape(title)}</div>'
        f'<div class="mitems">{bowls}</div></div>'
    )


def meal_board(meal_config, meal_plan, food_database):
    rows = "".join(
        meal_row_html(title, meal_plan.get(key, {}), food_database)
        for title, key in meal_config
    )

    st.html(
        '<div class="board">'
        '<div class="head" style="margin-bottom:14px"><div>'
        '<div class="h" style="font-size:19px">Personalized meal plan</div>'
        '<div class="mut">Illustrative research output, not a clinically prescribed kidney diet.</div>'
        '</div><span class="pill">Daily plan</span></div>'
        + rows
        + '</div>'
    )


def show_clinical(clinical, notebook=None):
    entries = []

    if isinstance(clinical, dict):
        for key, value in clinical.items():
            entries.append(
                (str(key).replace("_", " ").title(), str(value))
            )

    elif isinstance(clinical, list):
        for item in clinical:
            entries.append((None, str(item)))

    else:
        entries.append((None, str(clinical)))

    if notebook:
        lines = ""

        for key, value in entries:
            label = (
                f"<strong>{escape(key)}:</strong> "
                if key else ""
            )

            lines += (
                f'<div class="nl"><span class="ck">✓</span>'
                f'{label}{escape(value)}</div>'
            )

        st.html(
            f'<div class="note">'
            f'<div class="nt">{escape(str(notebook))}</div>'
            f'{lines}</div>'
        )

        return

    rows = ""

    for key, value in entries:
        if key:
            rows += (
                f'<div class="row"><b>{escape(key)}</b>'
                f'<span>{escape(value)}</span></div>'
            )
        else:
            rows += (
                f'<div class="row"><span>{escape(value)}</span></div>'
            )

    st.html(rows)


def show_footer():
    st.html(
        '<div class="foot">'
        '<strong>© 2026 Tushar Islam. All rights reserved.</strong><br>'
        'AI-Driven Nutrition Dashboard | PRE-CKD Research Platform<br>'
        'Research prototype — not intended for clinical diagnosis or treatment.'
        '</div>'
    )


# ===================== DATABASE =====================

try:
    init_db()

except Exception as error:
    st.error(f"Database initialization failed: {error}")
    st.stop()


# ===================== SIDEBAR =====================

if "navigation" not in st.session_state:
    st.session_state["navigation"] = "Overview"

if "navigation_target" in st.session_state:
    st.session_state["navigation"] = st.session_state.pop(
        "navigation_target"
    )

with st.sidebar:
    st.html(
        f'<div class="brand">'
        f'<i>{svg("leaf", 22, "#2E6B62")}</i>'
        f'<b>Pre-CKD AI</b></div>'
    )

    st.radio(
        "Navigation",
        ["Overview", "Patient Assessment", "Patient Records"],
        key="navigation",
        label_visibility="collapsed",
        format_func=lambda p: {
            "Overview": "🏠  Overview",
            "Patient Assessment": "📋  Patient Assessment",
            "Patient Records": "🗂️  Patient Records"
        }.get(p, p)
    )

    st.divider()

    st.html(
        '<div class="sidecard">'
        '<b>Research prototype</b>'
        'Model: Gradient Boosting<br>'
        'Dataset: NHANES 2017–2018<br>'
        'Target: Albuminuria screening<br>'
        'Version 1.0<br>'
        'Not for clinical use.</div>'
    )


page = st.session_state["navigation"]


# ===================== OVERVIEW =====================

if page == "Overview":

    page_header(
        "Dashboard overview",
        "AI-driven nutrition and albuminuria screening research workspace"
    )

    st.warning(
        "This application is a research prototype. "
        "It does not diagnose CKD or replace professional medical advice."
    )

    try:
        patients = get_patients()
        total_patients = len(patients) if patients is not None else 0

    except Exception:
        total_patients = 0

    if "assessment" in st.session_state:

        result = st.session_state["assessment"]

        prediction = result.get("prediction", {})
        diet = result.get("diet", {})

        nutrition = diet.get("nutritional_assessment", {})
        totals = diet.get("daily_nutrient_totals", {})

        score = pct_value(prediction.get("probability"))

        c = st.columns(4)

        with c[0]:
            kpi(
                "Patient records",
                total_patients,
                "Stored records",
                "user"
            )

        with c[1]:
            kpi(
                "Latest BMI",
                f"{safe_float(result.get('bmi')):.1f}",
                "kg/m²",
                "bmi"
            )

        with c[2]:
            kpi(
                "Daily calories",
                f"{safe_float(nutrition.get('estimated_daily_calories')):.0f}",
                "kcal/day",
                "cal"
            )

        with c[3]:
            kpi(
                "Model score",
                f"{score:.1f}%",
                "Screening estimate",
                "chart"
            )

        section(
            "Latest patient assessment",
            "Summary of the most recent assessment."
        )

        left, right = st.columns(2)

        with left:
            info_card(
                "Patient",
                result.get("patient_name", "Patient"),
                "Latest registered patient"
            )

        with right:
            info_card(
                "AI screening",
                prediction.get("result", "Not available"),
                "Research screening estimate only"
            )

        section(
            "Nutritional snapshot",
            "Daily nutrient estimates from the generated meal plan."
        )

        nutrient_bars(totals, nutrition)

    else:

        c = st.columns(4)

        with c[0]:
            kpi(
                "Patient records",
                total_patients,
                "Registered patients",
                "user"
            )

        with c[1]:
            kpi(
                "AI models",
                "01",
                "Screening model",
                "chart"
            )

        with c[2]:
            kpi(
                "Food database",
                len(get_food_database()),
                "Food entries",
                "db"
            )

        with c[3]:
            kpi(
                "Dataset",
                "NHANES",
                "2017–2018",
                "drop"
            )

        section(
            "Welcome to Pre-CKD AI",
            "An integrated research platform for nutritional assessment."
        )

        left, right = st.columns(2)

        with left:
            info_card(
                "AI albuminuria screening",
                "Gradient Boosting",
                "Estimates the likelihood of albuminuria from selected clinical features."
            )

        with right:
            info_card(
                "Personalized nutrition",
                "Dietary assessment",
                "Generates an illustrative meal plan and nutrient summary."
            )

        section("Platform modules")

        modules = [
            (
                "01",
                "Patient Registration",
                "Patient information and clinical measurements."
            ),
            (
                "02",
                "AI Screening",
                "Model-based albuminuria screening estimate."
            ),
            (
                "03",
                "Diet Recommendation",
                "Dietary guidance and meal plan."
            ),
            (
                "04",
                "Nutrient Analytics",
                "Calories, protein and mineral estimates."
            ),
            (
                "05",
                "Clinical Assessment",
                "Screening flags for selected clinical markers."
            ),
            (
                "06",
                "PDF Reporting",
                "Downloadable patient assessment report."
            )
        ]

        for number, title, description in modules:
            with st.expander(f"{number}  |  {title}"):
                st.write(description)

    st.divider()

    if st.button(
        "＋ Start new patient assessment",
        use_container_width=True
    ):
        st.session_state["navigation_target"] = "Patient Assessment"
        st.rerun()


# ===================== PATIENT ASSESSMENT =====================

elif page == "Patient Assessment":

    page_header(
        "Patient registration and assessment",
        "Enter patient information and run the AI-assisted research assessment."
    )

    st.info(
        "Please enter accurate information. "
        "This prototype is intended for research and educational use."
    )

    with st.form("patient_form"):

        st.markdown("### Basic information")

        col1, col2 = st.columns(2)

        with col1:
            patient_name = st.text_input("Patient Name")

            age = st.number_input(
                "Age (years)",
                min_value=18,
                max_value=120,
                value=45
            )

            gender = st.selectbox(
                "Gender",
                ["Male", "Female"]
            )

            weight = st.number_input(
                "Weight (kg)",
                min_value=1.0,
                max_value=300.0,
                value=65.0,
                step=0.5
            )

        with col2:
            height = st.number_input(
                "Height (cm)",
                min_value=50.0,
                max_value=250.0,
                value=170.0,
                step=0.5
            )

            egfr = st.number_input(
                "eGFR (mL/min/1.73m²)",
                min_value=0.0,
                max_value=200.0,
                value=90.0,
                step=0.1
            )

        st.divider()

        st.markdown("### Laboratory information")

        col1, col2, col3 = st.columns(3)

        with col1:
            creatinine = st.number_input(
                "Serum Creatinine (mg/dL)",
                min_value=0.01,
                max_value=30.0,
                value=1.0,
                step=0.01
            )

            bun = st.number_input(
                "BUN (mg/dL)",
                min_value=0.0,
                max_value=300.0,
                value=15.0
            )

            albumin = st.number_input(
                "Serum Albumin (g/dL)",
                min_value=0.0,
                max_value=10.0,
                value=4.0,
                step=0.1
            )

        with col2:
            potassium = st.number_input(
                "Potassium (mmol/L)",
                min_value=0.0,
                max_value=15.0,
                value=4.2,
                step=0.1
            )

            phosphorus = st.number_input(
                "Phosphorus (mg/dL)",
                min_value=0.0,
                max_value=20.0,
                value=3.5,
                step=0.1
            )

            sodium = st.number_input(
                "Sodium (mmol/L)",
                min_value=0.0,
                max_value=200.0,
                value=140.0
            )

        with col3:
            calcium = st.number_input(
                "Calcium (mg/dL)",
                min_value=0.0,
                max_value=30.0,
                value=9.0,
                step=0.1
            )

            glucose = st.number_input(
                "Glucose (mg/dL)",
                min_value=0.0,
                max_value=1000.0,
                value=100.0
            )

            uacr = st.number_input(
                "UACR (mg/g)",
                min_value=0.0,
                max_value=10000.0,
                value=10.0,
                step=1.0
            )

        st.divider()

        submitted = st.form_submit_button(
            "Save Patient & Run AI Assessment",
            use_container_width=True
        )

    # ---------- RUN ASSESSMENT ----------

    if submitted:

        if not patient_name.strip():
            st.error("Please enter the patient name.")

        elif weight <= 0 or height <= 0 or creatinine <= 0:
            st.error("Please enter valid positive measurements.")

        else:

            model_input = {
                "age": age,
                "gender_code": 1 if gender == "Male" else 2,
                "creatinine_mg_dl": creatinine,
                "bun_mg_dl": bun,
                "potassium_mmol_l": potassium,
                "phosphorus_mg_dl": phosphorus,
                "albumin_g_dl": albumin
            }

            patient_data = {
                "age": age,
                "gender": gender,
                "weight": weight,
                "height": height,
                "egfr": egfr,
                "creatinine": creatinine,
                "bun": bun,
                "potassium": potassium,
                "phosphorus": phosphorus,
                "albumin": albumin,
                "sodium": sodium,
                "calcium": calcium,
                "glucose": glucose,
                "uacr": uacr
            }

            try:

                with st.spinner(
                    "Running AI screening and generating nutrition assessment..."
                ):

                    prediction = predict_albuminuria_risk(model_input)

                    diet = generate_diet_recommendation(
                        age,
                        gender.lower(),
                        weight,
                        height
                    )

                    clinical = assess_clinical_markers(
                        potassium,
                        phosphorus,
                        sodium,
                        albumin,
                        calcium,
                        glucose,
                        uacr
                    )

                    save_patient(
                        patient_name.strip(),
                        age,
                        gender,
                        weight,
                        egfr,
                        creatinine,
                        potassium,
                        phosphorus,
                        height,
                        bun,
                        albumin,
                        sodium,
                        calcium,
                        glucose,
                        uacr
                    )

                    bmi = weight / ((height / 100) ** 2)

                    st.session_state["assessment"] = {
                        "prediction": prediction,
                        "diet": diet,
                        "clinical": clinical,
                        "patient_name": patient_name.strip(),
                        "patient_data": patient_data,
                        "bmi": bmi
                    }

                st.success(
                    "Patient saved and assessment completed successfully."
                )

            except Exception as error:
                st.error(f"Assessment failed: {error}")

    # ---------- DISPLAY ASSESSMENT RESULT ----------

    if "assessment" in st.session_state:

        result = st.session_state["assessment"]

        prediction = result["prediction"]
        diet = result["diet"]
        clinical = result["clinical"]

        patient_data = result["patient_data"]

        nutrition = diet.get("nutritional_assessment", {})
        guidance = diet.get("food_guidance", {})
        meal_plan = diet.get("quantified_meal_plan", {})
        totals = diet.get("daily_nutrient_totals", {})
        validation = diet.get("nutritional_validation", {})
        safety = diet.get("medical_safety", [])

        st.divider()

        st.html(
            f'<div class="card head"><div>'
            f'<div class="h" style="font-size:26px">'
            f'{escape(str(result["patient_name"]))}</div>'
            f'<div class="mut" style="font-size:13px;margin-top:2px">'
            f'Assessment results · {patient_data["age"]} years · '
            f'{escape(patient_data["gender"])} · '
            f'{patient_data["weight"]:.1f} kg</div>'
            f'</div></div>'
        )

        # ---------- CORRECTED NUTRITION DATA MAPPING ----------

        calories = safe_float(
            nutrition.get("estimated_daily_calories")
        )

        protein_reference = nutrition.get(
            "general_protein_reference",
            {}
        )

        if not isinstance(protein_reference, dict):
            protein_reference = {}

        protein_min = safe_float(
            protein_reference.get("minimum_g_per_day")
        )

        protein_max = safe_float(
            protein_reference.get("maximum_g_per_day")
        )

        # ---------- KPI CARDS ----------

        c = st.columns(4)

        with c[0]:
            kpi(
                "BMI",
                f"{result['bmi']:.2f}",
                "kg/m²",
                "bmi"
            )

        with c[1]:
            kpi(
                "Estimated calories",
                f"{calories:.0f}",
                "kcal/day",
                "cal"
            )

        with c[2]:
            kpi(
                "Protein reference",
                f"{protein_min:.1f}–{protein_max:.1f}",
                "g/day",
                "protein"
            )

        with c[3]:
            kpi(
                "eGFR",
                f"{patient_data['egfr']:.1f}",
                "mL/min/1.73m²",
                "drop"
            )

        # ---------- AI SCORE ----------

        score = pct_value(
            prediction.get("probability")
        )

        threshold = pct_value(
            prediction.get("threshold")
        )

        # ---------- CORRECTED CALORIE VALIDATION MAPPING ----------

        target = safe_float(
            validation.get("estimated_calorie_target")
        )

        meal_cal = safe_float(
            validation.get("meal_plan_calories")
        )

        diff = safe_float(
            validation.get("calorie_difference")
        )

        # ---------- MEAL DATA ----------

        food_database = get_food_database()

        meal_config = [
            ("Breakfast", "breakfast"),
            ("Lunch", "lunch"),
            ("Afternoon Snack", "afternoon_snack"),
            ("Dinner", "dinner")
        ]

        main_col, side_col = st.columns([2.3, 1])

        with main_col:
            meal_board(
                meal_config,
                meal_plan,
                food_database
            )

        with side_col:

            overview_card(
                meal_cal,
                target,
                diff,
                totals,
                nutrition
            )

            ring_card(
                "AI albuminuria screening",
                f"{score:.1f}%",
                "model score",
                score,
                "#4E9A74",
                str(prediction.get("result", "Not available")),
                note=(
                    f"{prediction.get('model_name', 'Research model')} "
                    f"· threshold {threshold:.1f}%"
                )
            )

        st.caption(
            "The score is a research model output, not a calibrated clinical "
            "risk estimate or CKD diagnosis. Protein values are generic "
            "reference estimates, not an individualized CKD dietary "
            "prescription. The meal plan and its nutrient values are "
            "illustrative and require further food-composition verification "
            "and clinical review."
        )

        # ---------- FOOD GUIDANCE ----------

        section(
            "Food guidance",
            "Suggested foods and foods to limit according to the general guidance module."
        )

        col1, col2 = st.columns(2)

        for column, title, key, mark in [
            (col1, "Suggested foods", "suggested_foods", "✓"),
            (col2, "Foods to limit", "foods_to_limit", "•")
        ]:

            values = guidance.get(key, [])

            if not isinstance(values, list):
                values = [values]

            body = "".join(
                f'<div class="row"><span>'
                f'<b style="color:var(--g)">{mark}</b> '
                f'{escape(str(v))}</span></div>'
                for v in values
            )

            with column:
                st.html(
                    f'<div class="card">'
                    f'<div class="h" style="font-size:17px;margin-bottom:12px">'
                    f'{title}</div>{body}</div>'
                )

        if guidance.get("important_note"):
            st.info(guidance["important_note"])

        # ---------- CLINICAL MARKER ASSESSMENT ----------

        section(
            "Clinical marker assessment",
            "Screening flags for selected laboratory measurements."
        )

        show_clinical(clinical)

        st.caption(
            "A single UACR measurement cannot establish CKD. "
            "Chronic kidney abnormalities generally need to persist "
            "for at least three months."
        )

        # ---------- NUTRITIONAL VALIDATION ----------

        section(
            "Nutritional plan validation",
            "Comparison of estimated targets and meal-plan nutrient totals."
        )

        st.html(
            f'<div class="card">'
            f'<div class="row"><b>Protein status</b>'
            f'<span>{escape(str(validation.get("protein_status", "Not available")))}</span></div>'
            f'<div class="mut">'
            f'{escape(str(validation.get("clinical_note", "Nutritional validation is an approximate research comparison.")))}'
            f'</div></div>'
        )

        # ---------- MEDICAL SAFETY ----------

        section(
            "Medical safety and important notes",
            "Important limitations of this research prototype."
        )

        show_clinical(
            safety,
            notebook="Safety notes"
        )

        st.info(
            "Consult a qualified healthcare professional or renal dietitian "
            "before making dietary changes based on kidney-related laboratory results."
        )

        # ---------- PDF REPORT ----------

        section(
            "Assessment report",
            "Generate and download the patient assessment report."
        )

        try:

            st.download_button(
                "Download Patient Assessment PDF",
                data=create_assessment_pdf(result),
                file_name="pre_ckd_assessment_report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        except Exception as error:
            st.error(f"PDF generation failed: {error}")


# ===================== PATIENT RECORDS =====================

elif page == "Patient Records":

    page_header(
        "Patient records",
        "View and manage saved patient assessment records."
    )

    try:

        patients = get_patients()

        if patients is not None and len(patients) > 0:

            columns = [
                "ID",
                "Name",
                "Age",
                "Gender",
                "Weight",
                "eGFR",
                "Creatinine",
                "Potassium",
                "Phosphorus",
                "Height",
                "BUN",
                "Albumin",
                "Sodium",
                "Calcium",
                "Glucose",
                "UACR"
            ]

            df = pd.DataFrame(
                patients,
                columns=columns
            )

            c = st.columns(3)

            with c[0]:
                kpi(
                    "Total patients",
                    len(df),
                    "Database records",
                    "user"
                )

            with c[1]:
                kpi(
                    "Database status",
                    "Connected",
                    "SQLite database",
                    "db"
                )

            with c[2]:
                kpi(
                    "Stored fields",
                    len(df.columns),
                    "Patient data fields",
                    "chart"
                )

            section(
                "Search patient records",
                "Search by patient name."
            )

            search = st.text_input(
                "Search patient",
                placeholder="Enter patient name..."
            )

            filtered_df = df.copy()

            if search.strip():
                filtered_df = df[
                    df["Name"].astype(str).str.contains(
                        search.strip(),
                        case=False,
                        na=False
                    )
                ]

            st.dataframe(
                filtered_df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download Patient Records (CSV)",
                data=filtered_df.to_csv(
                    index=False
                ).encode("utf-8-sig"),
                file_name="pre_ckd_patient_records.csv",
                mime="text/csv",
                use_container_width=True
            )

        else:

            st.info(
                "No patient records found. "
                "Register a patient to view records here."
            )

            if st.button("Register New Patient"):
                st.session_state["navigation_target"] = "Patient Assessment"
                st.rerun()

    except Exception as error:
        st.error(f"Could not load patient records: {error}")


# ===================== FOOTER =====================

show_footer()