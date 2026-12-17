import os
import re
import time

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv

load_dotenv(override=True)
st.set_page_config(page_title="Swiggy Live Ops & AI Strategy", page_icon="🧡", layout="wide")
ORANGE, DARK = "#FC8019", "#1E222F"
BANDS = ("Under ₹200", "₹200–400", "₹400–700", "₹700+")
FONTS = ["Arial", "Helvetica", "Verdana", "Tahoma", "Trebuchet MS", "Georgia",
         "Times New Roman", "Courier New", "Segoe UI", "Roboto"]
FONT_DEFAULTS = {"f_family": "Arial", "f_size": 12, "f_color": "#000000"}


def init_state():
    st.session_state.setdefault("deleted", set())
    for k, v in FONT_DEFAULTS.items():
        st.session_state.setdefault(k, v)


init_state()

st.markdown(f"""
<style>
[data-stale="true"] {{ opacity: 1 !important; transition: none !important; filter: none !important; }}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{ background-color: #F4F5F7 !important; color: {DARK} !important; }}
.stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp span, .stApp label, .stApp div {{ color: {DARK}; }}
.stApp h2, .stApp h3 {{ font-weight: 800 !important; }}
.swiggy-banner {{ background: linear-gradient(90deg, {ORANGE} 0%, #FF9F43 100%); padding: 16px 22px; border-radius: 12px; margin-bottom: 14px; box-shadow: 0 4px 12px rgba(252,128,25,0.22); }}
.swiggy-banner h1 {{ margin: 0 !important; font-size: 1.7rem !important; font-weight: 800 !important; color: #FFF !important; }}
.swiggy-banner p {{ margin: 4px 0 0 0 !important; font-size: 0.92rem !important; font-weight: 600 !important; color: #FFF !important; }}
div[data-testid="stMetric"] {{ background-color: #FFF !important; border-left: 6px solid {ORANGE}; padding: 14px 16px; border-radius: 10px; box-shadow: 0 2px 8px rgba(30,34,47,0.08); }}
div[data-testid="stMetricLabel"] p {{ color: #535665 !important; font-weight: 700 !important; }}
div[data-testid="stMetricValue"] div {{ color: {DARK} !important; font-weight: 900 !important; font-size: 1.75rem !important; }}
div.stButton > button {{ background-color: {ORANGE} !important; color: #FFF !important; border: none !important; border-radius: 8px; font-weight: 700 !important; }}
div.stButton > button span, div.stButton > button p {{ color: #FFF !important; }}
/* ---- visibility fixes (work on light and dark Streamlit themes) ---- */
[data-testid="stSidebar"], [data-testid="stSidebar"] > div {{ background-color: #FFFFFF !important; }}
[data-testid="stSidebar"] *, [data-testid="stSidebar"] label p, [data-testid="stSidebar"] h3 {{ color: {DARK} !important; }}
div[data-baseweb="select"] > div {{ background-color: #FFFFFF !important; border: 1px solid #D0D4DC !important; }}
div[data-baseweb="select"] * {{ color: {DARK} !important; }}
div[data-baseweb="select"] input {{ -webkit-text-fill-color: {DARK} !important; }}
[data-testid="stSidebar"] span[data-baseweb="tag"] {{ background-color: {ORANGE} !important; }}
[data-testid="stSidebar"] span[data-baseweb="tag"] * {{ color: #FFFFFF !important; }}
[data-testid="stSidebar"] div.stButton > button, [data-testid="stSidebar"] div.stButton > button * {{ color: #FFFFFF !important; }}
div[data-baseweb="popover"] ul, div[data-baseweb="popover"] li {{ background-color: #FFFFFF !important; color: {DARK} !important; }}
div[data-baseweb="popover"] li:hover {{ background-color: #FFE8D2 !important; }}
div[data-testid="stPopoverBody"] {{ background-color: #FFFFFF !important; }}
div[data-testid="stPopoverBody"] * {{ color: {DARK}; }}
div[data-testid="stPopover"] > div > button, div[data-testid="stPopover"] button {{ background-color: #FFFFFF !important; border: 1px solid #D0D4DC !important; border-radius: 8px !important; }}
div[data-testid="stPopover"] button * {{ color: {DARK} !important; font-weight: 600 !important; }}
div[data-testid="stExpander"] {{ background-color: #FFFFFF !important; border-radius: 10px !important; }}
div[data-testid="stAlert"] {{ background-color: #FFF1E3 !important; border-left: 6px solid {ORANGE} !important; }}
div[data-testid="stAlert"] *, div[data-testid="stAlert"] p {{ color: {DARK} !important; }}
div[data-testid="stMetricDelta"], div[data-testid="stMetricDelta"] * {{ color: #535665 !important; background: transparent !important; font-weight: 600 !important; }}
button[data-baseweb="tab"] p {{ color: {DARK} !important; font-weight: 700 !important; }}
div[data-testid="stRadio"] label p, div[data-testid="stExpander"] summary p {{ color: {DARK} !important; }}
div[data-testid="stTextInput"] input {{ background-color: #FFFFFF !important; color: {DARK} !important; -webkit-text-fill-color: {DARK} !important; border: 2px solid {ORANGE} !important; border-radius: 10px !important; padding: 12px 14px !important; font-size: 1rem !important; }}
div[data-testid="stTextInput"] input::placeholder {{ color: #8A8FA0 !important; -webkit-text-fill-color: #8A8FA0 !important; }}
div[data-testid="stTextInput"] div[data-baseweb="input"], div[data-testid="stTextInput"] div[data-baseweb="base-input"] {{ background-color: #FFFFFF !important; border-radius: 10px !important; }}
div[data-testid="stForm"] {{ border: none !important; padding: 0 !important; }}
div[data-testid="stFormSubmitButton"] > button {{ background-color: {ORANGE} !important; border: none !important; border-radius: 8px !important; height: 3.1rem; }}
div[data-testid="stFormSubmitButton"] > button * {{ color: #FFFFFF !important; font-weight: 700 !important; }}
</style>
<div class="swiggy-banner">
    <h1>🧡 Swiggy Live Operations & AI Strategy Suite</h1>
    <p>Real-Time Google Sheet Sync • Executive Benchmarks • Natural-Language Sector & Strategy Engine</p>
</div>
""", unsafe_allow_html=True)


def _notice(msg, bg, icon):
    import html as _html
    st.markdown(
        f'<div style="background:{bg}; border-left:6px solid {ORANGE}; border-radius:10px; '
        f'padding:12px 16px; margin:8px 0;">'
        f'<span style="color:#FFFFFF !important; font-weight:600; font-size:0.95rem;">'
        f'{icon} {_html.escape(str(msg))}</span></div>',
        unsafe_allow_html=True,
    )


def notice_error(msg):
    _notice(msg, "#B42318", "❌")


def notice_warning(msg):
    _notice(msg, "#B54708", "⚠️")



# --- SWIGGY AUTHENTICATION GATE ---
# Credentials default to 106 / admin106; override with APP_USER_ID and APP_PASSWORD in .env
_USER_ID = os.getenv("APP_USER_ID", "106").strip()
_PASSWORD = os.getenv("APP_PASSWORD", "admin106")

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    _, mid_col, _ = st.columns((1.2, 1.4, 1.2))
    with mid_col:
        st.markdown(
            f"""
            <div style="background:#FFFFFF; padding:26px 28px; border-radius:14px;
                        border-top:6px solid {ORANGE}; box-shadow:0 6px 20px rgba(30,34,47,0.10);
                        margin-top:18px;">
                <h3 style="margin:0 0 6px 0; color:{DARK}; font-weight:800;">🔐 Operations Portal Login</h3>
                <p style="margin:0 0 14px 0; color:#535665; font-size:0.9rem;">
                    Enter your Swiggy Analytics credentials to access the live dashboard & AI engine.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.form("swiggy_login_form"):
            uid = st.text_input("User ID", placeholder="Enter User ID")
            pwd = st.text_input("Password", type="password", placeholder="Enter Password")
            submitted = st.form_submit_button("Sign In to Dashboard →", use_container_width=True)
            if submitted:
                if uid.strip() == _USER_ID and pwd == _PASSWORD:
                    st.session_state.authenticated = True
                    st.rerun()
                else:
                    notice_error("Invalid User ID or Password. Please try again.")
    st.stop()


# ----------------------------------------------------------------------------
# Chart helpers
# ----------------------------------------------------------------------------
def _label(axis, is_curr, dec, suffix):
    if is_curr:
        return "<b>₹%{" + axis + ":,.0f}</b>"
    return "<b>%{" + axis + ":,." + str(dec) + "f}" + suffix + "</b>"


def style_chart(fig, is_curr=False, suffix="", dec=1, show_labels=True):
    fig.update_layout(
        template="plotly_white", plot_bgcolor="#FFF", paper_bgcolor="#FFF",
        font=dict(color="#000000", size=12), title=dict(font=dict(size=15, color="#000000")),
        margin=dict(t=50, l=20, r=20, b=35), coloraxis_showscale=False,
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#ECEEF2")
    for tr in fig.data:
        if tr.type == "bar":
            try:
                tr.update(marker_cornerradius=8)  # needs plotly >= 6; harmless if unsupported
            except Exception:
                pass
            if show_labels:
                axis = "x" if getattr(tr, "orientation", "v") == "h" else "y"
                tr.update(texttemplate=_label(axis, is_curr, dec, suffix), textposition="outside", cliponaxis=False)
            if tr.marker.color is None or isinstance(tr.marker.color, str):
                tr.marker.color = ORANGE
    return fig


def bar_chart(df_in, x, y, title, is_curr=False, suffix="", dec=1, horiz=False, grad=False):
    kw = dict(color=y, color_continuous_scale=("#FFD5B8", ORANGE, "#C84B00")) if grad else {}
    fig = px.bar(df_in, x=x, y=y, orientation="h" if horiz else "v", title=title, **kw)
    fig = style_chart(fig, is_curr=is_curr, suffix=suffix, dec=dec)
    hi = float(df_in[x if horiz else y].max()) * 1.18
    if horiz:
        fig.update_xaxes(range=(0, hi))
    else:
        fig.update_yaxes(range=(0, hi))
    return fig


def apply_fonts(fig):
    """Applies the user's font family / size / colour (default black) to every text element."""
    fam = st.session_state["f_family"]
    size = int(st.session_state["f_size"])
    col = st.session_state["f_color"]
    fig.update_layout(
        font=dict(family=fam, size=size, color=col),
        title_font=dict(family=fam, size=size + 3, color=col),
        legend=dict(font=dict(family=fam, size=size, color=col), title=dict(font=dict(family=fam, size=size, color=col))),
    )
    axis_font = dict(family=fam, size=size, color=col)
    fig.update_xaxes(tickfont=axis_font, title_font=axis_font)
    fig.update_yaxes(tickfont=axis_font, title_font=axis_font)
    for tr in fig.data:
        if tr.type in ("bar", "scatter"):
            tr.update(textfont=dict(family=fam, size=max(size - 1, 6), color=col))
    return fig


# ----------------------------------------------------------------------------
# Editable / deletable chart cards + restore
# ----------------------------------------------------------------------------
def delete_chart(key):
    st.session_state["deleted"].add(key)


def restore_all():
    """One click: bring back every deleted chart, clear custom titles, reset fonts."""
    st.session_state["deleted"] = set()
    for k in list(st.session_state.keys()):
        if isinstance(k, str) and k.startswith("t_"):
            st.session_state[k] = ""
    for k, v in FONT_DEFAULTS.items():
        st.session_state[k] = v


def chart_card(key, fig, container=None):
    """Renders a chart with an Edit/Delete menu. Deleted charts stay hidden until 'Restore' is pressed."""
    if key in st.session_state["deleted"]:
        return
    box = container if container is not None else st
    fig = go.Figure(fig)  # copy so edits never leak into cached figures
    default_title = fig.layout.title.text or ""
    menu = box.popover("⚙️ Edit") if hasattr(box, "popover") else box.expander("⚙️ Edit")
    with menu:
        st.text_input("Chart title (blank = default)", key=f"t_{key}", placeholder=default_title)
        st.button("🗑 Delete this chart", key=f"d_{key}", on_click=delete_chart, args=(key,))
    custom = str(st.session_state.get(f"t_{key}", "")).strip()
    if custom:
        fig.update_layout(title_text=custom)
    apply_fonts(fig)
    box.plotly_chart(fig, use_container_width=True, theme=None, key=f"pc_{key}")


def render_toolbar():
    left, right = st.columns([6, 2])
    with left.expander("✏️ Edit chart fonts"):
        c1, c2, c3 = st.columns(3)
        c1.selectbox("Font", FONTS, key="f_family")
        c2.slider("Size", 8, 22, key="f_size")
        c3.color_picker("Color", key="f_color")
    n = len(st.session_state["deleted"])
    right.button(f"♻️ Restore All Charts ({n})" if n else "♻️ Restore All Charts",
                 on_click=restore_all, use_container_width=True, key="restore_btn")


# ----------------------------------------------------------------------------
# Data loading
# ----------------------------------------------------------------------------
@st.cache_data(ttl=25)
def load_clean_data():
    sid = os.getenv("SHEET_ID", "").strip()
    if not sid:
        raise ValueError("SHEET_ID is not set. Add SHEET_ID=<your sheet id> to your .env file.")
    url = f"https://docs.google.com/spreadsheets/d/{sid}/export?format=csv&t={int(time.time())}"
    raw = pd.read_csv(url)
    raw.columns = [c.strip().lower().replace(" ", "_") for c in raw.columns]

    for col in ("price", "avg_ratings", "total_ratings", "delivery_time"):
        if col in raw.columns:
            raw[col] = pd.to_numeric(raw[col], errors="coerce")
    for col in ("city", "area", "restaurant"):
        raw[col] = raw[col].astype(str).str.strip()
    raw["food_type"] = raw["food_type"].fillna("Unknown").astype(str)
    if "id" not in raw.columns:
        raw["id"] = np.arange(len(raw))

    z_cnt = int((raw["price"] <= 0).sum())
    d_cnt = int(raw.duplicated(subset=["restaurant", "area"]).sum())
    df = (raw.drop_duplicates(subset=["restaurant", "area"])
             .dropna(subset=["price", "avg_ratings", "delivery_time"])
             .query("price > 0").copy())
    df["price_band"] = pd.cut(df["price"], bins=[0, 199.99, 400, 700, 1e9], labels=list(BANDS)).astype(str)
    df["cuisine_list"] = df["food_type"].apply(lambda x: [c.strip() for c in x.split(",") if c.strip()])
    df_cuis = df.explode("cuisine_list").rename(columns={"cuisine_list": "cuisine"})
    return df, df_cuis, z_cnt, d_cnt


# ----------------------------------------------------------------------------
# Dashboard
# ----------------------------------------------------------------------------
def render_dashboard():
    try:
        df_clean, df_cuis_all, z_cnt, d_cnt = load_clean_data()
    except Exception as e:
        notice_error(f"Could not load the Google Sheet: {e}")
        st.caption("Make sure the sheet is shared as 'Anyone with the link – Viewer' and SHEET_ID is correct.")
        return

    with st.sidebar:
        st.markdown("### 🎛️ Dashboard Filters")
        if st.button("🔄 Sync Live Sheet", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
        cities = sorted(df_clean["city"].unique())
        sel_c = st.multiselect("City", cities, default=cities)
        areas = sorted(df_clean[df_clean["city"].isin(sel_c)]["area"].unique()) if sel_c else []
        sel_a = st.multiselect("Area (Optional)", areas)
        sel_cu = st.multiselect("Cuisine (Optional)", sorted(df_cuis_all["cuisine"].unique()))
        sel_b = st.multiselect("Price Band", list(BANDS), default=list(BANDS))
        r_min, r_max = float(df_clean["avg_ratings"].min()), float(df_clean["avg_ratings"].max())
        sel_r = st.slider("Rating Range", r_min, r_max, (r_min, r_max), step=0.1)
        d_min, d_max = int(df_clean["delivery_time"].min()), int(df_clean["delivery_time"].max())
        sel_d = st.slider("Delivery Time (mins)", d_min, d_max, (d_min, d_max))
        st.caption(f"🧹 Excluded **{z_cnt}** ₹0 rows & **{d_cnt}** duplicate pairs.")

    fdf = df_clean[
        df_clean["city"].isin(sel_c)
        & df_clean["price_band"].isin(sel_b)
        & df_clean["avg_ratings"].between(*sel_r)
        & df_clean["delivery_time"].between(*sel_d)
    ].copy()
    if sel_a:
        fdf = fdf[fdf["area"].isin(sel_a)]
    if sel_cu:
        fdf = fdf[fdf["cuisine_list"].apply(lambda lst: any(c in sel_cu for c in lst))]
    if fdf.empty:
        notice_warning("No restaurants match your current filters.")
        return

    fcuis = fdf.explode("cuisine_list").rename(columns={"cuisine_list": "cuisine"})
    if sel_cu:
        fcuis = fcuis[fcuis["cuisine"].isin(sel_cu)]

    weights = fdf["total_ratings"].fillna(1).clip(lower=1)
    w_rat = np.average(fdf["avg_ratings"], weights=weights)
    k1, k2, k3, k4, k5, k6 = st.columns(6)
    k1.metric("Total Restaurants", f"{len(fdf):,}")
    k2.metric("Weighted Rating", f"{w_rat:.2f} ⭐", delta=f"Simple: {fdf['avg_ratings'].mean():.2f}", delta_color="off")
    k3.metric("Avg Price (Two)", f"₹{fdf['price'].mean():,.0f}")
    k4.metric("Avg Delivery", f"{fdf['delivery_time'].mean():.1f} min")
    k5.metric("Total Ratings", f"{fdf['total_ratings'].sum() / 1e6:.2f}M")
    k6.metric("Unique Cuisines", f"{fcuis['cuisine'].nunique():,}")

    by_city = fdf.groupby("city").agg(n=("id", "count"), tr=("total_ratings", "sum"))
    top_city = by_city["tr"].idxmax()
    st.info(
        f"💡 **Insights:** Delivery vs. Rating corr: **{fdf['delivery_time'].corr(fdf['avg_ratings']):.2f}** • "
        f"Price vs. Rating corr: **{fdf['price'].corr(fdf['avg_ratings']):.2f}** • "
        f"**{top_city}** leads total engagement ({by_city.loc[top_city, 'n']:,} restaurants)."
    )

    t1, t2, t3, t4 = st.tabs(("🏙️ City Comparison", "🍜 Cuisine Analysis",
                              "💰 Pricing, Quality & Quadrant", "🏆 Restaurants, Areas & Chains"))

    # ---- Tab 1: City comparison
    with t1:
        ca = fdf.groupby("city", as_index=False).agg(
            restaurants=("id", "count"), avg_delivery=("delivery_time", "mean"),
            avg_price=("price", "mean"), avg_rating=("avg_ratings", "mean"),
            total_ratings=("total_ratings", "sum"))
        a1, a2 = st.columns(2)
        chart_card("city_restaurants", bar_chart(ca.sort_values("restaurants", ascending=False), "city", "restaurants",
                                                 "Restaurants per City", dec=0), a1)
        chart_card("city_delivery", bar_chart(ca.sort_values("avg_delivery", ascending=False), "city", "avg_delivery",
                                              "Avg Delivery Time by City (mins)", suffix="m", grad=True), a2)
        b1, b2, b3 = st.columns(3)
        chart_card("city_price", bar_chart(ca.sort_values("avg_price", ascending=False), "city", "avg_price",
                                           "Avg Price by City (₹)", is_curr=True), b1)
        f_r = bar_chart(ca.sort_values("avg_rating", ascending=False), "city", "avg_rating", "Avg Rating by City", dec=2)
        f_r.update_yaxes(range=(0, 5.2))
        chart_card("city_rating", f_r, b2)
        ca_k = ca.sort_values("total_ratings", ascending=False).assign(rk=lambda x: x["total_ratings"] / 1000.0)
        chart_card("city_popularity", bar_chart(ca_k, "city", "rk", "Total Popularity Ratings by City (K)",
                                                suffix="K", dec=0), b3)

    # ---- Tab 2: Cuisine analysis
    with t2:
        cag = fcuis.groupby("cuisine", as_index=False).agg(
            count=("id", "count"), avg_rating=("avg_ratings", "mean"), avg_price=("price", "mean"))
        c1, c2 = st.columns(2)
        top10 = cag.sort_values("count", ascending=False).head(10).sort_values("count")
        chart_card("cuis_top10", bar_chart(top10, "count", "cuisine", "Top 10 Cuisines by Count", dec=0, horiz=True), c1)
        qc = cag[cag["count"] >= 30].sort_values("avg_rating", ascending=False).head(15)
        if not qc.empty:
            fs = style_chart(px.scatter(qc, x="avg_price", y="avg_rating", size="count", text="cuisine",
                                        color="avg_rating", color_continuous_scale=("#FFD5B8", ORANGE, DARK),
                                        title="Cuisine Rating vs. Price (≥30 Outlets)"), show_labels=False)
            fs.update_traces(textposition="top center")
            chart_card("cuis_scatter", fs, c2)
        else:
            c2.info("Not enough cuisines with ≥30 outlets under current filters.")
        top12 = cag.sort_values("count", ascending=False).head(12)["cuisine"]
        hm = fcuis[fcuis["cuisine"].isin(top12)].pivot_table(
            index="cuisine", columns="city", values="id", aggfunc="count", fill_value=0)
        if not hm.empty:
            fhm = px.imshow(hm, text_auto=True, aspect="auto",
                            color_continuous_scale=("#FFF5EE", ORANGE, "#9A3412"),
                            title="Cuisine × City Heatmap (Top 12)")
            fhm.update_layout(paper_bgcolor="#FFF", coloraxis_showscale=False)
            chart_card("cuis_heatmap", fhm)

    # ---- Tab 3: Pricing, quality, quadrant
    with t3:
        p1, p2 = st.columns(2)
        pb = fdf["price_band"].value_counts().reindex(list(BANDS)).fillna(0).reset_index()
        pb.columns = ["price_band", "count"]
        chart_card("price_band", bar_chart(pb, "price_band", "count", "Price Band Distribution", dec=0), p1)
        chart_card("rating_hist", style_chart(px.histogram(fdf, x="avg_ratings", nbins=20,
                                                           title="Rating Distribution Histogram"), dec=0), p2)
        p3, p4 = st.columns(2)
        samp = fdf.sample(min(2500, len(fdf)), random_state=42)
        chart_card("price_vs_rating", style_chart(px.scatter(samp, x="price", y="avg_ratings", color="city",
                                                             opacity=0.65, title="Price vs. Rating by City"),
                                                  show_labels=False), p3)
        fdf["sla"] = np.where(fdf["delivery_time"] > 60, "Over 60 min (SLA Breach)", "≤ 60 min (On Target)")
        fd = style_chart(px.histogram(fdf, x="delivery_time", color="sla", nbins=30,
                                      color_discrete_map={"≤ 60 min (On Target)": ORANGE,
                                                          "Over 60 min (SLA Breach)": DARK},
                                      title="Delivery Time Distribution (>60 min Highlighted)"),
                         show_labels=False)
        fd.add_vline(x=60, line_dash="dash", line_color="#DC2626")
        chart_card("delivery_hist", fd, p4)

        md, mr = fdf["delivery_time"].median(), fdf["avg_ratings"].median()
        fq = style_chart(px.scatter(fdf.sample(min(2000, len(fdf)), random_state=42), x="delivery_time",
                                    y="avg_ratings", color="city", opacity=0.6,
                                    title=f"Quadrant: Rating vs. Delivery Time (Medians: {md:.0f}m, {mr:.2f}⭐)"),
                         show_labels=False)
        fq.add_vline(x=md, line_dash="dot", line_color=DARK)
        fq.add_hline(y=mr, line_dash="dot", line_color=DARK)
        chart_card("quadrant", fq)

    # ---- Tab 4: Restaurants, areas, chains
    with t4:
        r1, r2 = st.columns(2)
        tr = (fdf.sort_values(["total_ratings", "avg_ratings"], ascending=False).head(10)
                 .sort_values("total_ratings")
                 .assign(lbl=lambda d: d["restaurant"] + " (" + d["city"] + ")"))
        chart_card("top_restaurants", bar_chart(tr, "total_ratings", "lbl", "Top 10 Restaurants by Total Ratings",
                                                dec=0, horiz=True), r1)
        ta = (fdf.groupby(["area", "city"], as_index=False)["id"].count()
                 .sort_values("id", ascending=False).head(10).sort_values("id")
                 .assign(lbl=lambda d: d["area"] + " (" + d["city"] + ")"))
        chart_card("top_areas", bar_chart(ta, "id", "lbl", "Top 10 Areas by Restaurant Count", dec=0, horiz=True), r2)

        r3, r4 = st.columns(2)
        tmp = fdf.assign(w=fdf["total_ratings"].fillna(1).clip(lower=1))
        tmp["wx"] = tmp["avg_ratings"] * tmp["w"]
        aq = tmp.groupby(["area", "city"], as_index=False).agg(
            tot=("total_ratings", "sum"), w=("w", "sum"), wx=("wx", "sum"))
        aq["wr"] = aq["wx"] / aq["w"]
        ba = (aq[aq["tot"] >= 3000].sort_values("wr", ascending=False).head(10).sort_values("wr")
                .assign(lbl=lambda d: d["area"] + " (" + d["city"] + ")"))
        if not ba.empty:
            fba = bar_chart(ba, "wr", "lbl", "Best-Rated Areas (Weighted, ≥3,000 Ratings)", dec=2, horiz=True)
            fba.update_xaxes(range=(0, 5.3))
            chart_card("best_areas", fba, r3)
        else:
            r3.info("No areas with ≥3,000 ratings under current filters.")
        ch = fdf["restaurant"].value_counts().head(10).reset_index()
        ch.columns = ["chain", "outlets"]
        chart_card("top_chains", bar_chart(ch.sort_values("outlets"), "outlets", "chain",
                                           "Top 10 Chains by Outlet Count", dec=0, horiz=True), r4)


# ----------------------------------------------------------------------------
# AI search bar (always on top of the page)
# ----------------------------------------------------------------------------
CHART_WORDS = re.compile(
    r"(chart|graph|plot|visuali[sz]|heat\s?map|histogram|scatter|\bpie\b|diagram|चार्ट|ग्राफ|नक्शा)", re.I)


def _strip_fences(text):
    text = text.strip()
    fence = chr(96) * 3
    if text.startswith(fence):
        text = text[3:]
        if text.lower().startswith("python"):
            text = text[6:]
    if text.endswith(fence):
        text = text[:-3]
    return text.strip()


def run_ai(q):
    """Asks Gemini; returns a result dict (kept in session_state so reruns don't re-call the API)."""
    res = {"id": int(time.time() * 1000), "q": q, "answer": None, "table": None,
           "figs": [], "code": "", "error": None}
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        res["error"] = "GEMINI_API_KEY is not set. Add it to your .env file and restart."
        return res
    wants_chart = bool(CHART_WORDS.search(q))
    try:
        from google import genai  # lazy import so the dashboard works without the package
        df_l, df_cl, _, _ = load_clean_data()
        chart_rule = (
            "The user explicitly asked for a chart/graph: store 1-4 Plotly Express figures that match exactly "
            "what was requested in a list named figs."
            if wants_chart else
            "The user did NOT ask for a chart: set figs = [] and create no figures."
        )
        prompt = (
            f"You are a Principal Data Analyst & Strategist at Swiggy. You have pandas DataFrames: "
            f"df ({len(df_l)} restaurants, columns {list(df_l.columns)}) and df_cuisines "
            f"(same data exploded by a 'cuisine' column). User question (English, Hindi or Hinglish): {q}\\n"
            "Write ONLY executable Python code (no markdown fences, no explanations).\\n"
            "1) Compute everything from the data first (groupby, rankings, medians, shares...). Never invent numbers.\\n"
            "2) Store in a variable named answer a markdown STRING made of clear, specific, actionable bullet "
            "points that use real numbers from the data. Use a '### 🔎 Key Insights' list (3-5 bullets) followed by "
            "a '### 🎯 What to work on & how' list (3-6 bullets: which city / cuisine / price tier / area to focus "
            "on, the data evidence, and the concrete action to take). Build the string with f-strings from the "
            "computed values.\\n"
            "3) Write answer in the SAME language as the question (English, Hindi in Devanagari, or Hinglish in "
            "Roman script).\\n"
            "4) Optionally store a small supporting DataFrame (max 15 rows) in a variable named table.\\n"
            f"5) {chart_rule}\\n"
            "Use only df, df_cuisines, pd, np, px. For charts use "
            "color_discrete_sequence=['#FC8019', '#1E222F', '#FF9F43', '#686B78']. "
            "Do not read files or access the network."
        )
        primary = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
        models = list(dict.fromkeys([primary, "gemini-3.5-flash-lite", "gemini-3-flash-preview", "gemini-2.5-flash"]))
        client = genai.Client(api_key=api_key)
        resp, last_err = None, None
        for model_name in models:  # fall back to the next model if one is busy/unavailable
            try:
                resp = client.models.generate_content(model=model_name, contents=prompt)
                break
            except Exception as e:
                last_err = e
                time.sleep(1)
        if resp is None:
            res["error"] = f"All Gemini models are temporarily busy: {last_err}"
            return res
        code = _strip_fences(resp.text or "")
        res["code"] = code
        scope = {"df": df_l.copy(), "df_cuisines": df_cl.copy(), "pd": pd, "np": np, "px": px,
                 "answer": None, "table": None, "figs": []}
        exec(code, scope)  # single dict as globals so lambdas/comprehensions can see df, px, etc.
        res["answer"] = scope.get("answer")
        res["table"] = scope.get("table")
        figs = list(scope.get("figs") or []) if wants_chart else []  # charts only when asked
        for fig in figs:
            style_chart(fig).update_yaxes(automargin=True)
        res["figs"] = figs
    except Exception as e:
        res["error"] = f"Calculation Error: {e}"
    return res


def show_ai_result(res):
    st.markdown(f"### 📌 {res['q']}")
    if res["error"]:
        notice_error(res["error"])
    ans = res["answer"]
    if isinstance(ans, pd.DataFrame):
        st.dataframe(ans, use_container_width=True)
    elif isinstance(ans, (list, tuple)):
        st.markdown("\n".join(f"- {x}" for x in ans))
    elif ans is not None:
        st.markdown(str(ans))
    if isinstance(res.get("table"), pd.DataFrame) and not res["table"].empty:
        st.dataframe(res["table"], use_container_width=True)
    figs = res["figs"]
    for i in range(0, len(figs), 2):
        cols = st.columns(2) if len(figs) > 1 else [st.container()]
        for j, col in enumerate(cols):
            if i + j < len(figs):
                chart_card(f"ai_{res['id']}_{i + j}", figs[i + j], col)
    if res["code"]:
        with st.expander("🔍 View Generated Python Code"):
            st.code(res["code"], language="python")


def render_search_form():
    with st.form("ai_search_form", clear_on_submit=False):
        c1, c2 = st.columns([7, 1])
        q = c1.text_input(
            "Search", label_visibility="collapsed",
            placeholder="🔍 Ask in English, Hindi or Hinglish — e.g. Which sector should I focus on and how?")
        go_btn = c2.form_submit_button("Ask AI", use_container_width=True)
    if go_btn and q.strip():
        with st.spinner("Analyzing live Google Sheet & formulating strategy..."):
            st.cache_data.clear()
            st.session_state["ai_result"] = run_ai(q.strip())


def render_ai_result():
    res = st.session_state.get("ai_result")
    if res:
        with st.container(border=True):
            show_ai_result(res)
            if st.button("✖ Clear answer", key="clear_ai"):
                st.session_state.pop("ai_result", None)
                st.rerun()


# ----------------------------------------------------------------------------
# Page
# ----------------------------------------------------------------------------
render_search_form()
render_toolbar()
render_ai_result()
render_dashboard()