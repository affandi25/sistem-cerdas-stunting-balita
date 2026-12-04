from __future__ import annotations

from html import escape
from pathlib import Path

import streamlit as st

from src.service import DEFAULT_DEPTH, ModelService, ValidationError
from src.tree_svg import render_tree_svg

DATA_PATH = Path(__file__).resolve().parent / "data" / "data_balita.csv"

st.set_page_config(
    page_title="Cek Stunting Balita Indonesia — Knowledge-Based Learning",
    page_icon="🩺",
    layout="wide",
)

NEO_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Space+Grotesk:wght@500;600;700&display=swap');

#MainMenu, footer, [data-testid="stToolbar"] { visibility: hidden; height: 0; }
header[data-testid="stHeader"] { background: transparent !important; height: 0.5rem !important; }

html, body, [class*="css"], .stApp {
  font-family: 'Space Grotesk', sans-serif !important;
  background-color: #FFFFFF !important;
  color: #000000 !important;
}
::selection { background: #B8FF00; color: #000000; }

.block-container {
  max-width: 1240px;
  padding-top: 1.25rem !important;
  padding-bottom: 3rem !important;
}

/* NEO-BRUTALIST BORDERED CONTAINERS */
[data-testid="stVerticalBlockBorderWrapper"] {
  background: #FFFFFF !important;
  border: 2.5px solid #000000 !important;
  border-radius: 10px !important;
  box-shadow: 5px 5px 0 #000000 !important;
  padding: 20px 22px !important;
  margin-bottom: 16px !important;
}

.neo-header {
  display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 16px;
  background: #FFFFFF; border: 2.5px solid #000000; border-radius: 10px;
  padding: 18px 22px; box-shadow: 5px 5px 0 #000000; margin-bottom: 20px;
}
.neo-brand { display: flex; align-items: center; gap: 14px; }
.neo-mark {
  width: 46px; height: 46px; background: #B8FF00; border: 2.5px solid #000000;
  border-radius: 8px; box-shadow: 3px 3px 0 #000000; display: grid; place-items: center; flex-shrink: 0;
}
.neo-header h1 { margin: 0; font-size: 1.65rem; font-weight: 700; letter-spacing: -0.03em; line-height: 1.15; }
.neo-header p { margin: 3px 0 0; font-size: 0.88rem; color: #3F3F46; font-weight: 500; }
.neo-acc {
  background: #B8FF00; border: 2.5px solid #000000; border-radius: 8px;
  padding: 8px 14px; box-shadow: 3px 3px 0 #000000; font-weight: 700;
  display: flex; align-items: center; gap: 10px;
}
.neo-acc span { font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.04em; }
.neo-acc strong { font-family: 'JetBrains Mono', monospace; font-size: 1.1rem; }

.card-title { margin: 0; font-size: 1.25rem; font-weight: 700; letter-spacing: -0.02em; }
.card-sub { margin: 4px 0 14px; font-size: 0.88rem; color: #3F3F46; }
.field-title { font-size: 0.88rem; font-weight: 700; margin: 10px 0 4px; display: flex; justify-content: space-between; }
.field-unit { font-family: 'JetBrains Mono', monospace; font-size: 0.76rem; color: #3F3F46; }
.mini-cap {
  font-size: 0.74rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;
  margin: 14px 0 6px; padding-top: 12px; border-top: 2px dashed #000000;
}

.neo-empty {
  background: #F4F4F2; border: 2px dashed #000000; border-radius: 8px;
  padding: 44px 20px; text-align: center; margin-top: 8px;
}
.empty-plus {
  width: 48px; height: 48px; margin: 0 auto 12px; background: #B8FF00;
  border: 2.5px solid #000000; border-radius: 8px; box-shadow: 3px 3px 0 #000000;
  display: grid; place-items: center; font-size: 1.5rem; font-weight: 700;
}

.neo-verdict {
  display: flex; justify-content: space-between; align-items: center; gap: 12px;
  border: 2.5px solid #000000; border-radius: 8px; padding: 16px 18px;
  box-shadow: 3px 3px 0 #000000; margin: 8px 0 12px;
}
.sev-normal { background: #B8FF00; color: #000000; }
.sev-tall { background: #FFFFFF; color: #000000; }
.sev-warning { background: #F4F4F2; color: #000000; }
.sev-critical { background: #000000; color: #FFFFFF; }
.sev-critical .v-conf { color: #B8FF00; }
.v-tag { display: block; font-size: 0.72rem; font-weight: 700; letter-spacing: 0.06em; }
.v-title { display: block; font-size: 1.35rem; font-weight: 700; margin-top: 2px; }
.v-conf { font-family: 'JetBrains Mono', monospace; font-size: 1.45rem; font-weight: 700; }

.neo-step {
  display: flex; gap: 10px; align-items: flex-start; padding: 8px 11px;
  border: 2px solid #000000; border-radius: 6px; margin-bottom: 7px; font-weight: 600; font-size: 0.86rem;
}
.neo-step-num {
  min-width: 24px; height: 24px; background: #B8FF00; border: 2px solid #000000;
  border-radius: 4px; display: inline-flex; align-items: center; justify-content: center;
  font-family: 'JetBrains Mono', monospace; font-size: 0.76rem; font-weight: 700;
}
.neo-advice {
  background: #F2FFD4; border: 2px solid #000000; border-radius: 8px;
  padding: 13px 16px; margin: 14px 0;
}
.neo-advice ul { margin: 6px 0 0; padding-left: 18px; font-size: 0.86rem; }
.neo-rule {
  background: #F4F4F2; border: 2px solid #000000; border-radius: 8px;
  padding: 12px 14px; font-family: 'JetBrains Mono', monospace; font-size: 0.8rem;
}
.neo-rule-row {
  display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px;
  border: 2px solid #000000; border-radius: 8px; padding: 10px 13px; margin-bottom: 8px;
  background: #FFFFFF;
}
.neo-rule-row.active { background: #B8FF00; box-shadow: 3px 3px 0 #000000; }
.neo-badge {
  display: inline-block; padding: 2px 9px; border: 2px solid #000000; border-radius: 4px;
  font-size: 0.75rem; font-weight: 700;
}

.legend-strip { display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0 12px; }
.legend-pill {
  display: inline-flex; align-items: center; gap: 6px; font-size: 0.76rem; font-weight: 700;
  padding: 4px 10px; border: 2px solid #000000; border-radius: 6px; background: #FFFFFF;
}
.sw { width: 11px; height: 11px; border: 2px solid #000000; display: inline-block; }

.neo-stat {
  border: 2px solid #000000; border-radius: 8px; padding: 14px; box-shadow: 3px 3px 0 #000000;
  background: #FFFFFF;
}
.neo-stat.lime { background: #B8FF00; }
.neo-stat span { display: block; font-size: 0.72rem; font-weight: 700; }
.neo-stat strong { font-family: 'JetBrains Mono', monospace; font-size: 1.45rem; }

.neo-cm { width: 100%; border-collapse: collapse; border: 2px solid #000000; font-size: 0.82rem; }
.neo-cm th, .neo-cm td { border: 2px solid #000000; padding: 9px 8px; text-align: center; }
.neo-cm th { background: #F4F4F2; font-weight: 700; }
.neo-cm td { font-family: 'JetBrains Mono', monospace; font-weight: 700; }
.neo-cm td.diag { background: #B8FF00; }

.imp-head { display: flex; justify-content: space-between; font-size: 0.84rem; font-weight: 700; margin: 8px 0 4px; }
.imp-track { height: 14px; border: 2px solid #000000; border-radius: 5px; background: #F4F4F2; overflow: hidden; }
.imp-fill { height: 100%; background: #B8FF00; border-right: 2px solid #000000; }

/* STREAMLIT WIDGET OVERRIDES */
div.stButton > button {
  background-color: #FFFFFF !important; color: #000000 !important;
  border: 2.5px solid #000000 !important; border-radius: 8px !important;
  box-shadow: 3px 3px 0 #000000 !important; font-weight: 700 !important;
  padding: 0.55rem 0.9rem !important;
}
div.stButton > button[kind="primary"] {
  background-color: #B8FF00 !important; color: #000000 !important;
}
div.stButton > button:hover {
  background-color: #F2FFD4 !important;
}
div.stButton > button[kind="primary"]:hover {
  background-color: #A3E600 !important;
}
div.stButton > button:active {
  transform: translate(2px, 2px) !important; box-shadow: 1px 1px 0 #000000 !important;
}
[data-testid="stNumberInput"] input {
  border: 2px solid #000000 !important; border-radius: 6px !important;
  background: #F4F4F2 !important; font-family: 'JetBrains Mono', monospace !important;
  font-weight: 700 !important;
}
.stTabs [data-baseweb="tab-list"] { gap: 10px; border-bottom: none !important; margin-bottom: 12px; }
.stTabs [data-baseweb="tab-highlight"] { display: none !important; }
button[data-baseweb="tab"] {
  font-weight: 700 !important; border: 2.5px solid #000000 !important;
  border-radius: 8px !important; padding: 10px 18px !important;
  background: #FFFFFF !important; color: #000000 !important;
  box-shadow: 3px 3px 0 #000000 !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
  background: #B8FF00 !important; box-shadow: 2px 2px 0 #000000 !important;
}
</style>
"""
st.markdown(NEO_CSS, unsafe_allow_html=True)


@st.cache_resource
def get_service() -> ModelService:
    return ModelService(DATA_PATH)


service = get_service()

defaults = {
    "max_depth": DEFAULT_DEPTH,
    "criterion": "entropy",
    "gender_val": 1,
    "age_num": 24,
    "age_sld": 24,
    "height_num": 86.0,
    "height_sld": 86.0,
    "last_result": None,
    "history": [],
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


def sync_age_from_num() -> None:
    st.session_state.age_sld = int(st.session_state.age_num)


def sync_age_from_sld() -> None:
    st.session_state.age_num = int(st.session_state.age_sld)


def sync_height_from_num() -> None:
    st.session_state.height_sld = float(st.session_state.height_num)


def sync_height_from_sld() -> None:
    st.session_state.height_num = float(st.session_state.height_sld)


def set_gender(val: int) -> None:
    st.session_state.gender_val = val


def run_check(gender_val: int, age_val: int, height_val: float, save: bool = True) -> None:
    try:
        res = service.predict(
            {"gender": gender_val, "age_months": age_val, "height_cm": height_val},
            max_depth=st.session_state.max_depth,
            criterion=st.session_state.criterion,
        )
        st.session_state.last_result = res
        if save:
            st.session_state.history.insert(
                0,
                {
                    "gender": gender_val,
                    "age_months": age_val,
                    "height_cm": height_val,
                    "result": res,
                },
            )
            st.session_state.history = st.session_state.history[:6]
    except ValidationError as exc:
        st.error(str(exc))


def apply_preset(vals: dict) -> None:
    st.session_state.gender_val = int(vals["gender"])
    st.session_state.age_num = int(vals["age_months"])
    st.session_state.age_sld = int(vals["age_months"])
    st.session_state.height_num = float(vals["height_cm"])
    st.session_state.height_sld = float(vals["height_cm"])
    run_check(int(vals["gender"]), int(vals["age_months"]), float(vals["height_cm"]), save=True)


def reset_form() -> None:
    st.session_state.gender_val = 1
    st.session_state.age_num = 24
    st.session_state.age_sld = 24
    st.session_state.height_num = 86.0
    st.session_state.height_sld = 86.0
    st.session_state.last_result = None


def set_model_config(criterion: str | None = None, depth: int | None = None) -> None:
    if criterion is not None:
        st.session_state.criterion = criterion
    if depth is not None:
        st.session_state.max_depth = depth
    if st.session_state.last_result is not None:
        prev = st.session_state.last_result["input_features"]
        run_check(int(prev["gender"]), int(prev["age_months"]), float(prev["height_cm"]), save=False)


model_data = service.get_model_payload(
    max_depth=st.session_state.max_depth,
    criterion=st.session_state.criterion,
)
acc_pct = f"{model_data['metrics']['accuracy'] * 100:.1f}%"

st.markdown(
    f"""
    <div class="neo-header">
      <div class="neo-brand">
        <div class="neo-mark">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#000" stroke-width="2.5" stroke-linecap="square">
            <rect x="9" y="3" width="6" height="5"></rect>
            <rect x="3" y="16" width="6" height="5"></rect>
            <rect x="15" y="16" width="6" height="5"></rect>
            <path d="M12 8v4"></path><path d="M6 16v-4h12v4"></path>
          </svg>
        </div>
        <div>
          <h1>Cek Stunting Balita Indonesia</h1>
          <p>Knowledge-Based Learning &middot; Decision Tree (Balita 0&ndash;60 Bulan)</p>
        </div>
      </div>
      <div class="neo-acc"><span>Akurasi Uji</span><strong>{acc_pct}</strong></div>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_cek, tab_ai = st.tabs(
    ["1. Cek Balita", f"2. Otak AI & Akurasi ({model_data['rule_count']} aturan)"]
)

with tab_cek:
    col_in, col_out = st.columns([0.95, 1.05], gap="large")

    with col_in:
        with st.container(border=True):
            st.markdown(
                '<h2 class="card-title">Isi 3 Data Balita</h2>'
                '<p class="card-sub">Pilih jenis kelamin, umur, dan tinggi badan lalu klik tombol hijau lime.</p>',
                unsafe_allow_html=True,
            )

            st.markdown('<div class="field-title"><span>1. Jenis Kelamin</span></div>', unsafe_allow_html=True)
            g1, g2 = st.columns(2)
            with g1:
                st.button(
                    "Laki-laki ✓" if st.session_state.gender_val == 1 else "Laki-laki",
                    type="primary" if st.session_state.gender_val == 1 else "secondary",
                    use_container_width=True,
                    on_click=set_gender,
                    args=(1,),
                )
            with g2:
                st.button(
                    "Perempuan ✓" if st.session_state.gender_val == 0 else "Perempuan",
                    type="primary" if st.session_state.gender_val == 0 else "secondary",
                    use_container_width=True,
                    on_click=set_gender,
                    args=(0,),
                )

            st.markdown(
                '<div class="field-title"><span>2. Umur Balita</span><span class="field-unit">0 – 60 bulan</span></div>',
                unsafe_allow_html=True,
            )
            a1, a2 = st.columns([1, 2.2])
            with a1:
                st.number_input(
                    "Umur", min_value=0, max_value=60, step=1,
                    key="age_num", on_change=sync_age_from_num, label_visibility="collapsed",
                )
            with a2:
                st.slider(
                    "Umur slider", min_value=0, max_value=60, step=1,
                    key="age_sld", on_change=sync_age_from_sld, label_visibility="collapsed",
                )

            st.markdown(
                '<div class="field-title"><span>3. Tinggi Badan</span><span class="field-unit">40 – 128 cm</span></div>',
                unsafe_allow_html=True,
            )
            h1, h2 = st.columns([1, 2.2])
            with h1:
                st.number_input(
                    "Tinggi", min_value=40.0, max_value=128.0, step=0.5,
                    key="height_num", on_change=sync_height_from_num, label_visibility="collapsed",
                )
            with h2:
                st.slider(
                    "Tinggi slider", min_value=40.0, max_value=128.0, step=0.5,
                    key="height_sld", on_change=sync_height_from_sld, label_visibility="collapsed",
                )

            st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
            b1, b2 = st.columns([2.2, 1])
            with b1:
                if st.button("Cek Status Balita →", type="primary", use_container_width=True):
                    run_check(
                        int(st.session_state.gender_val),
                        int(st.session_state.age_num),
                        float(st.session_state.height_num),
                        save=True,
                    )
            with b2:
                st.button("Reset", use_container_width=True, on_click=reset_form)

            st.markdown('<div class="mini-cap">Contoh cepat (untuk demo):</div>', unsafe_allow_html=True)
            pcols = st.columns(3)
            for idx, preset in enumerate(model_data["presets"]):
                with pcols[idx]:
                    st.button(
                        preset["label"],
                        key=f"preset_{preset['id']}",
                        use_container_width=True,
                        on_click=apply_preset,
                        args=(preset["values"],),
                    )

    with col_out:
        with st.container(border=True):
            st.markdown(
                '<h2 class="card-title">Hasil Pengecekan</h2>'
                '<p class="card-sub">Status pertumbuhan, alasan AI, dan saran tindak lanjut muncul di sini.</p>',
                unsafe_allow_html=True,
            )
            res = st.session_state.last_result
            if res is None:
                st.markdown(
                    """
                    <div class="neo-empty">
                      <div class="empty-plus">+</div>
                      <strong>Belum ada balita yang dicek.</strong>
                      <p style="margin:8px auto 0;max-width:38ch;color:#3F3F46;font-size:0.88rem;">
                        Isi 3 data balita di sebelah kiri lalu klik <strong>Cek Status Balita</strong>
                        (atau pilih salah satu contoh cepat).
                      </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                steps_html = "".join(
                    f'<div class="neo-step"><span class="neo-step-num">{s["step"]}</span>'
                    f'<span>{escape(s["human_reason"])}</span></div>'
                    for s in res["trace"]
                )
                advice_html = "".join(f"<li>{escape(tip)}</li>" for tip in res["advice"])
                st.markdown(
                    f"""
                    <div class="neo-verdict sev-{res['severity']}">
                      <div>
                        <span class="v-tag">STATUS GIZI BALITA</span>
                        <span class="v-title">{escape(res['prediction_label'].upper())}</span>
                      </div>
                      <div style="text-align:right;">
                        <span class="v-tag">KEYAKINAN AI</span>
                        <span class="v-conf">{res['confidence']}%</span>
                      </div>
                    </div>
                    <p style="font-weight:600;color:#3F3F46;margin-bottom:14px;">{escape(res['summary'])}</p>
                    <div style="font-weight:700;font-size:0.84rem;margin-bottom:8px;">KENAPA HASILNYA BEGINI?</div>
                    {steps_html}
                    <div class="neo-advice">
                      <strong>SARAN TINDAK LANJUT</strong>
                      <ul>{advice_html}</ul>
                    </div>
                    <div class="neo-rule">
                      <div style="font-weight:700;margin-bottom:5px;">ATURAN AI AKTIF [{escape(res['rule_id'] or '-')}]</div>
                      <div>{escape(res['rule_text'])}</div>
                      <div style="margin-top:6px;color:#3F3F46;">Didukung {res['leaf_samples']} data balita serupa pada data latih.</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    if st.session_state.history:
        with st.container(border=True):
            h1, h2 = st.columns([4, 1])
            with h1:
                st.markdown('<h2 class="card-title">Riwayat Cek Sesi Ini</h2>', unsafe_allow_html=True)
            with h2:
                if st.button("Hapus Riwayat", use_container_width=True):
                    st.session_state.history = []
                    st.rerun()
            for idx, item in enumerate(st.session_state.history):
                g_str = "Laki-laki" if item["gender"] == 1 else "Perempuan"
                r = item["result"]
                st.markdown(
                    f"""
                    <div class="neo-rule-row">
                      <span><strong>#{len(st.session_state.history) - idx}</strong> &middot; {g_str}, {item['age_months']} bln, {item['height_cm']} cm</span>
                      <span class="neo-badge sev-{r['severity']}">{escape(r['short_label'].upper())} ({r['confidence']}%)</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

with tab_ai:
    with st.container(border=True):
        st.markdown(
            '<h2 class="card-title">1. Pohon Keputusan (Decision Tree)</h2>'
            '<p class="card-sub">Jalur balita terakhir ditandai warna <strong>hijau lime</strong>. Ubah kriteria atau kedalaman pohon untuk eksperimen langsung.</p>',
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns([1, 1.3])
        with c1:
            st.markdown('<div class="field-title"><span>Kriteria Split</span></div>', unsafe_allow_html=True)
            cr1, cr2 = st.columns(2)
            with cr1:
                st.button(
                    "Entropy",
                    type="primary" if st.session_state.criterion == "entropy" else "secondary",
                    use_container_width=True,
                    on_click=set_model_config,
                    kwargs={"criterion": "entropy"},
                )
            with cr2:
                st.button(
                    "Gini",
                    type="primary" if st.session_state.criterion == "gini" else "secondary",
                    use_container_width=True,
                    on_click=set_model_config,
                    kwargs={"criterion": "gini"},
                )
        with c2:
            st.markdown('<div class="field-title"><span>Kedalaman Pohon (max_depth)</span></div>', unsafe_allow_html=True)
            dcols = st.columns(4)
            for idx, d in enumerate((4, 5, 6, 7)):
                with dcols[idx]:
                    st.button(
                        str(d),
                        key=f"depth_{d}",
                        type="primary" if st.session_state.max_depth == d else "secondary",
                        use_container_width=True,
                        on_click=set_model_config,
                        kwargs={"depth": d},
                    )

        st.markdown(
            """
            <div class="legend-strip">
              <span class="legend-pill"><i class="sw" style="background:#B8FF00;"></i>Jalur Aktif / Normal</span>
              <span class="legend-pill"><i class="sw" style="background:#FFFFFF;"></i>Tinggi / Cabang</span>
              <span class="legend-pill"><i class="sw" style="background:#F4F4F2;"></i>Pendek</span>
              <span class="legend-pill"><i class="sw" style="background:#000000;"></i>Sangat Pendek</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        active_ids = st.session_state.last_result["path_node_ids"] if st.session_state.last_result else []
        st.markdown(render_tree_svg(model_data["tree"], active_ids), unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown(
            '<h2 class="card-title">2. Basis Pengetahuan (Aturan IF–THEN)</h2>'
            '<p class="card-sub">Aturan yang otomatis dipelajari dari data balita. Aturan yang cocok dengan pengecekan terakhir ditandai <strong>hijau lime</strong>.</p>',
            unsafe_allow_html=True,
        )
        filter_opt = st.selectbox(
            "Filter kategori status gizi",
            ["all", "severely stunted", "stunted", "normal", "tinggi"],
            format_func=lambda v: {
                "all": "Semua Kategori",
                "severely stunted": "Sangat Pendek",
                "stunted": "Pendek",
                "normal": "Normal",
                "tinggi": "Tinggi",
            }[v],
        )
        active_rule_id = st.session_state.last_result["rule_id"] if st.session_state.last_result else None
        filtered_rules = [
            r for r in model_data["rules"] if filter_opt == "all" or r["prediction"] == filter_opt
        ]
        for rule in filtered_rules[:30]:
            cls = "active" if rule["id"] == active_rule_id else ""
            st.markdown(
                f"""
                <div class="neo-rule-row {cls}">
                  <span style="font-family:'JetBrains Mono',monospace;font-size:0.8rem;">
                    <strong>[{rule['id']}]</strong> {escape(rule['rule_text'])}
                  </span>
                  <span class="neo-badge sev-{rule['severity']}">{escape(rule['short_label'])} &middot; {rule['confidence']}% ({rule['support']})</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        if len(filtered_rules) > 30:
            st.caption(f"Menampilkan 30 dari {len(filtered_rules)} aturan. Gunakan filter di atas untuk melihat kategori tertentu.")

    with st.container(border=True):
        st.markdown(
            '<h2 class="card-title">3. Akurasi Model &amp; Sumber Dataset</h2>'
            '<p class="card-sub">Evaluasi dilakukan pada 20% data uji (1.200 balita) yang tidak ikut digunakan saat proses <em>learning</em>.</p>',
            unsafe_allow_html=True,
        )
        ds = model_data["dataset"]
        s1, s2, s3, s4 = st.columns(4)
        s1.markdown(f'<div class="neo-stat lime"><span>AKURASI DATA UJI</span><strong>{acc_pct}</strong></div>', unsafe_allow_html=True)
        s2.markdown(f'<div class="neo-stat"><span>DATA LATIH (80%)</span><strong>{ds["train_samples"]:,}</strong></div>', unsafe_allow_html=True)
        s3.markdown(f'<div class="neo-stat"><span>DATA UJI (20%)</span><strong>{ds["test_samples"]:,}</strong></div>', unsafe_allow_html=True)
        s4.markdown(f'<div class="neo-stat"><span>TOTAL DATASET ASLI</span><strong>{ds["total_raw"]:,}</strong></div>', unsafe_allow_html=True)

        st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)
        e1, e2 = st.columns([1.15, 0.85], gap="large")
        with e1:
            st.markdown("**Confusion Matrix (4×4)**")
            names = model_data["metrics"]["label_names"]
            matrix = model_data["metrics"]["confusion_matrix"]
            header_cells = "".join(f"<th>{escape(n)}</th>" for n in names)
            rows_html = ""
            for r_idx, row in enumerate(matrix):
                cells = "".join(
                    f'<td class="{"diag" if r_idx == c_idx else ""}">{val}</td>'
                    for c_idx, val in enumerate(row)
                )
                rows_html += f"<tr><th>{escape(names[r_idx])}</th>{cells}</tr>"
            st.markdown(
                f'<table class="neo-cm"><thead><tr><th>Aktual \\ Prediksi</th>{header_cells}</tr></thead><tbody>{rows_html}</tbody></table>',
                unsafe_allow_html=True,
            )
        with e2:
            st.markdown("**Pengaruh Fitur & Referensi Dataset**")
            imp_html = "".join(
                f'<div class="imp-head"><span>{escape(item["label"])}</span><span>{item["score"]}%</span></div>'
                f'<div class="imp-track"><div class="imp-fill" style="width:{item["score"]}%"></div></div>'
                for item in model_data["metrics"]["feature_importance"]
            )
            st.markdown(imp_html, unsafe_allow_html=True)
            st.markdown(
                f'<div class="neo-rule" style="margin-top:14px;">'
                f'<strong>{escape(ds["source_name"])}</strong><br/>'
                f'{escape(ds["source_authors"])}<br/>'
                f'<a href="{escape(ds["source_url"])}" target="_blank" style="color:#000;">github.com/sains-data/Stunting_MLOps</a>'
                f'</div>',
                unsafe_allow_html=True,
            )
