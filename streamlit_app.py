from __future__ import annotations

import json
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from src.dataset import CLASS_INFO, CLASS_ORDER
from src.service import ModelService

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "data_balita.csv"
WEB_DIR = BASE_DIR / "web"

st.set_page_config(
    page_title="Cek Stunting Balita Indonesia — Knowledge-Based Learning",
    page_icon="🩺",
    layout="wide",
)

st.markdown(
    """
    <style>
      #MainMenu, footer, header[data-testid="stHeader"], [data-testid="stToolbar"] {
        display: none !important;
      }
      html, body, .stApp {
        margin: 0 !important;
        padding: 0 !important;
        background: #FFFFFF !important;
        overflow: hidden !important;
      }
      .block-container {
        padding: 0 !important;
        margin: 0 !important;
        max-width: 100% !important;
      }
      iframe {
        width: 100vw !important;
        height: 100vh !important;
        border: none !important;
        display: block !important;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def build_standalone_html() -> str:
    service = ModelService(DATA_PATH)
    models = {
        f"{crit}_{depth}": service.get_model_payload(max_depth=depth, criterion=crit)
        for crit in ("entropy", "gini")
        for depth in (4, 5, 6, 7)
    }

    html = (WEB_DIR / "index.html").read_text(encoding="utf-8")
    css = (WEB_DIR / "styles.css").read_text(encoding="utf-8")
    tree_js = (WEB_DIR / "tree_viz.js").read_text(encoding="utf-8")
    app_js = (WEB_DIR / "app.js").read_text(encoding="utf-8")

    bundle = {
        "models": models,
        "classInfo": CLASS_INFO,
        "classOrder": list(CLASS_ORDER),
    }
    bundle_json = json.dumps(bundle, ensure_ascii=False).replace("</", "<\\/")

    shim_js = f"""
(() => {{
  const BUNDLE = {bundle_json};

  function makeResponse(status, obj) {{
    return Promise.resolve({{
      ok: status >= 200 && status < 300,
      status,
      json: () => Promise.resolve(obj),
    }});
  }}

  function formatHumanReason(feature, threshold, branch, val) {{
    if (feature === "gender") {{
      return branch === "left"
        ? "Jenis kelamin balita Perempuan"
        : "Jenis kelamin balita Laki-laki";
    }}
    if (feature === "age_months") {{
      const comp = branch === "left"
        ? `di bawah atau sama dengan ${{Number(threshold).toFixed(1)}} bulan`
        : `lebih dari ${{Number(threshold).toFixed(1)}} bulan`;
      return `Umur balita (${{Math.round(val)}} bulan) berada ${{comp}}`;
    }}
    const comp = branch === "left"
      ? `≤ ${{Number(threshold).toFixed(1)}} cm`
      : `> ${{Number(threshold).toFixed(1)}} cm`;
    return `Tinggi badan (${{Number(val).toFixed(1)}} cm) berada pada rentang ${{comp}}`;
  }}

  function predictLocal(modelData, features, maxDepth, criterion) {{
    const g = Number(features.gender);
    const age = Number(features.age_months);
    const h = Number(features.height_cm);
    if (!Number.isFinite(g) || (g !== 0 && g !== 1)) {{
      return [400, {{ error: "Nilai 'Jenis Kelamin' harus 0 atau 1." }}];
    }}
    if (!Number.isFinite(age) || age < 0 || age > 60) {{
      return [400, {{ error: "Nilai 'Umur Balita' harus di rentang 0–60." }}];
    }}
    if (!Number.isFinite(h) || h < 40 || h > 128) {{
      return [400, {{ error: "Nilai 'Tinggi Badan' harus di rentang 40–128." }}];
    }}

    const clean = {{ gender: g, age_months: age, height_cm: h }};
    let node = modelData.tree;
    const pathNodeIds = [node.id];
    const trace = [];
    const labelMap = {{
      gender: "Jenis Kelamin",
      age_months: "Umur Balita",
      height_cm: "Tinggi Badan",
    }};

    while (!node.is_leaf) {{
      const val = clean[node.feature];
      const goLeft = val <= node.threshold;
      const branch = goLeft ? "left" : "right";
      trace.push({{
        step: trace.length + 1,
        node_id: node.id,
        feature: node.feature,
        feature_label: labelMap[node.feature] || node.feature,
        student_value: Number(val.toFixed(1)),
        threshold: node.threshold,
        condition_text: goLeft ? node.left_label : node.right_label,
        human_reason: formatHumanReason(node.feature, node.threshold, branch, val),
        branch,
        impurity: node.impurity,
        gain: node.gain,
        samples: node.samples,
      }});
      node = goLeft ? node.left : node.right;
      pathNodeIds.push(node.id);
    }}

    const matchedRule = modelData.rules.find((r) => r.id === node.rule_id);
    const total = node.samples || 1;
    const probs = {{}};
    for (const cls of BUNDLE.classOrder) {{
      probs[cls] = Number((((node.class_counts[cls] || 0) / total) * 100).toFixed(1));
    }}
    const info = BUNDLE.classInfo[node.prediction];

    return [200, {{
      prediction: node.prediction,
      prediction_label: info.label,
      short_label: info.short_label,
      severity: info.severity,
      summary: info.summary,
      advice: info.advice,
      confidence: node.confidence,
      probabilities: probs,
      leaf_samples: node.samples,
      rule_id: node.rule_id,
      rule_text: matchedRule ? matchedRule.rule_text : "",
      path_node_ids: pathNodeIds,
      trace,
      config: {{ max_depth: maxDepth, criterion }},
      input_features: clean,
    }}];
  }}

  const origFetch = window.fetch.bind(window);
  window.fetch = (input, init = {{}}) => {{
    const urlStr = typeof input === "string" ? input : input.url;
    if (urlStr.startsWith("/api/model")) {{
      const params = new URLSearchParams(urlStr.split("?")[1] || "");
      const depth = Number(params.get("max_depth") || 7);
      const crit = (params.get("criterion") || "entropy").toLowerCase();
      const model = BUNDLE.models[`${{crit}}_${{depth}}`];
      if (!model) return makeResponse(400, {{ error: "Konfigurasi model tidak valid." }});
      return makeResponse(200, model);
    }}
    if (urlStr.startsWith("/api/predict")) {{
      const body = JSON.parse(init.body || "{{}}");
      const depth = Number(body.max_depth || 7);
      const crit = String(body.criterion || "entropy").toLowerCase();
      const model = BUNDLE.models[`${{crit}}_${{depth}}`];
      if (!model) return makeResponse(400, {{ error: "Konfigurasi model tidak valid." }});
      const [status, payload] = predictLocal(model, body.features || {{}}, depth, crit);
      return makeResponse(status, payload);
    }}
    return origFetch(input, init);
  }};
}})();
"""

    html = html.replace(
        '<link rel="stylesheet" href="/styles.css" />',
        f"<style>\n{css}\n</style>",
    )
    html = html.replace(
        '<script src="/tree_viz.js"></script>',
        f"<script>\n{shim_js}\n</script>\n<script>\n{tree_js}\n</script>",
    )
    html = html.replace(
        '<script src="/app.js"></script>',
        f"<script>\n{app_js}\n</script>",
    )
    return html


components.html(build_standalone_html(), height=960, scrolling=True)
