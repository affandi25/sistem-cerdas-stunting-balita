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

html, body, [class*="css"], .stApp {
  font-family: 'Space Grotesk', sans-serif !important;
  background-color: #FFFFFF !important;
  color: #000000 !important;
}
.block-container {
  max-width: 1220px;
  padding-top: 1.5rem;
  padding-bottom: 3rem;
}
.neo-header {
  display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 16px;
  background: #FFFFFF; border: 2.5px solid #000000; border-radius: 10px;
  padding: 18px 22px; box-shadow: 5px 5px 0 #000000; margin-bottom: 20px;
}
.neo-header h1 { margin: 0; font-size: 1.65rem; font-weight: 700; letter-spacing: -0.03em; }
.neo-header p { margin: 4px 0 0; font-size: 0.9rem; color: #3F3F46; }
.neo-acc {
  background: #B8FF00; border: 2.5px solid #000000; border-radius: 8px;
  padding: 8px 14px; box-shadow: 3px 3px 0 #000000; font-weight: 700;
}
.neo-acc span { font-size: 0.75rem; text-transform: uppercase; margin-right: 8px; }
.neo-acc strong { font-family: 'JetBrains Mono', monospace; font-size: 1.1rem; }

.neo-card {
  background: #FFFFFF; border: 2.5px solid #000000; border-radius: 10px;
  padding: 20px 22px; box-shadow: 5px 5px 0 #000000; margin-bottom: 18px;
}
.neo-empty {
  background: #F4F4F2; border: 2px dashed #000000; border-radius: 8px;
  padding: 42px 20px; text-align: center;
}
.neo-verdict {
  display: flex; justify-content: space-between; align-items: center; gap: 12px;
  border: 2.5px solid #000000; border-radius: 8px; padding: 16px 18px;
  box-shadow: 3px 3px 0 #000000; margin-bottom: 14px;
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
  border: 2px solid #000000; border-radius: 6px; margin-bottom: 7px; font-weight: 600; font-size: 0.88rem;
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
.neo-advice ul { margin: 6px 0 0; padding-left: 18px; font-size: 0.88rem; }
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
  display: inline-block; padding: 2px 8px; border: 2px solid #000000; border-radius: 4px;
  font-size: 0.75rem; font-weight: 700;
}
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

div.stButton > button {
  background-color: #FFFFFF !important; color: #000000 !important;
  border: 2.5px solid #000000 !important; border-radius: 8px !important;
  box-shadow: 3px 3px 0 #000000 !important; font-weight: 700 !important;
}
div.stButton > button[kind="primary"] {
  background-color: #B8FF00 !important; color: #000000 !important;
}
div.stButton > button:hover {
  transform: translate(1px, 1px); box-shadow: 2px 2px 0 #000000 !important;
}
button[data-baseweb="tab"] {
  font-weight: 700 !important; border: 2px solid #000000 !important;
  border-radius: 8px !important; margin-right: 8px !important;
  padding: 8px 16px !important; background: #FFFFFF !important; color: #000000 !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
  background: #B8FF00 !important; box-shadow: 3px 3px 0 #000000 !important;
}
</style>
"""
st.markdown(NEO_CSS, unsafe_allow_html=True)


@st.cache_resource
def get_service() -> ModelService:
    return ModelService(DATA_PATH)


service = get_service()

if "max_depth" not in st.session_state:
    st.session_state.max_depth = DEFAULT_DEPTH
if "criterion" not in st.session_state:
    st.session_state.criterion = "entropy"
if "gender_label" not in st.session_state:
    st.session_state.gender_label = "Laki-laki"
if "age_months" not in st.session_state:
    st.session_state.age_months = 24
if "height_cm" not in st.session_state:
    st.session_state.height_cm = 86.0
if "last_result" not in st.session_state:
    st.session_state.last_result = None
if "history" not in st.session_state:
    st.session_state.history = []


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


model_data = service.get_model_payload(
    max_depth=st.session_state.max_depth,
    criterion=st.session_state.criterion,
)
acc_pct = f"{model_data['metrics']['accuracy'] * 100:.1f}%"

st.markdown(
    f"""
    <div class="neo-header">
      <div>
        <h1>Cek Stunting Balita Indonesia</h1>
        <p>Knowledge-Based Learning &middot; Decision Tree (Dataset Balita 0&ndash;60 Bulan)</p>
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
        st.subheader("Isi 3 Data Balita")
        st.caption("Pilih jenis kelamin, umur, dan tinggi badan lalu klik tombol hijau lime.")

        gender_choice = st.radio(
            "1. Jenis Kelamin",
            ["Laki-laki", "Perempuan"],
            horizontal=True,
            key="gender_label",
        )
        age_val = st.slider(
            "2. Umur Balita (bulan)", min_value=0, max_value=60, step=1, key="age_months"
        )
        height_val = st.slider(
            "3. Tinggi Badan (cm)", min_value=40.0, max_value=128.0, step=0.5, key="height_cm"
        )

        btn_c1, btn_c2 = st.columns([2, 1])
        with btn_c1:
            if st.button("Cek Status Balita →", type="primary", use_container_width=True):
                g_num = 1 if gender_choice == "Laki-laki" else 0
                run_check(g_num, int(age_val), float(height_val), save=True)
        with btn_c2:
            if st.button("Reset", use_container_width=True):
                st.session_state.last_result = None
                st.rerun()

        st.markdown("**Contoh cepat (untuk demo):**")
        pcols = st.columns(3)

        def apply_preset(vals: dict) -> None:
            st.session_state.gender_label = "Laki-laki" if vals["gender"] == 1 else "Perempuan"
            st.session_state.age_months = int(vals["age_months"])
            st.session_state.height_cm = float(vals["height_cm"])
            run_check(int(vals["gender"]), int(vals["age_months"]), float(vals["height_cm"]), save=True)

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
        st.subheader("Hasil Pengecekan")
        res = st.session_state.last_result
        if res is None:
            st.markdown(
                """
                <div class="neo-empty">
                  <strong>Belum ada balita yang dicek.</strong>
                  <p style="margin:8px 0 0;color:#3F3F46;">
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
                <div style="font-weight:700;font-size:0.86rem;margin-bottom:8px;">KENAPA HASILNYA BEGINI?</div>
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
        st.divider()
        h1, h2 = st.columns([4, 1])
        with h1:
            st.subheader("Riwayat Cek Sesi Ini")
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
    st.subheader("1. Pohon Keputusan (Decision Tree)")
    ctrl1, ctrl2 = st.columns(2)
    with ctrl1:
        new_crit = st.radio(
            "Kriteria Split",
            ["entropy", "gini"],
            format_func=lambda x: "Entropy (Information Gain)" if x == "entropy" else "Gini Impurity (CART)",
            horizontal=True,
            index=0 if st.session_state.criterion == "entropy" else 1,
        )
    with ctrl2:
        new_depth = st.select_slider(
            "Kedalaman Pohon (max_depth)", options=[4, 5, 6, 7], value=st.session_state.max_depth
        )

    if new_crit != st.session_state.criterion or new_depth != st.session_state.max_depth:
        st.session_state.criterion = new_crit
        st.session_state.max_depth = new_depth
        if st.session_state.last_result is not None:
            prev = st.session_state.last_result["input_features"]
            run_check(int(prev["gender"]), int(prev["age_months"]), float(prev["height_cm"]), save=False)
        st.rerun()

    active_ids = st.session_state.last_result["path_node_ids"] if st.session_state.last_result else []
    st.markdown(render_tree_svg(model_data["tree"], active_ids), unsafe_allow_html=True)

    st.subheader("2. Basis Pengetahuan (Aturan IF–THEN)")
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

    st.subheader("3. Akurasi Model & Sumber Dataset")
    ds = model_data["dataset"]
    s1, s2, s3, s4 = st.columns(4)
    s1.markdown(f'<div class="neo-stat lime"><span>AKURASI DATA UJI</span><strong>{acc_pct}</strong></div>', unsafe_allow_html=True)
    s2.markdown(f'<div class="neo-stat"><span>DATA LATIH (80%)</span><strong>{ds["train_samples"]:,}</strong></div>', unsafe_allow_html=True)
    s3.markdown(f'<div class="neo-stat"><span>DATA UJI (20%)</span><strong>{ds["test_samples"]:,}</strong></div>', unsafe_allow_html=True)
    s4.markdown(f'<div class="neo-stat"><span>TOTAL DATASET ASLI</span><strong>{ds["total_raw"]:,}</strong></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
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
        for item in model_data["metrics"]["feature_importance"]:
            st.markdown(f"**{item['label']}** — `{item['score']}%`")
            st.progress(min(100, int(round(item["score"]))))
        st.caption(f"Sumber: {ds['source_name']} — {ds['source_authors']} ({ds['source_url']})")
