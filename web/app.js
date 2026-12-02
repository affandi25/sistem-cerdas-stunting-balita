(() => {
  const state = {
    maxDepth: 7,
    criterion: "entropy",
    gender: 1,
    modelData: null,
    lastPrediction: null,
    ruleFilter: "all",
    history: [],
  };

  const els = {
    headerAccuracy: document.getElementById("header-accuracy"),
    tabRuleCount: document.getElementById("tab-rule-count"),
    globalAlert: document.getElementById("global-alert"),
    inputAge: document.getElementById("input-age"),
    sliderAge: document.getElementById("slider-age"),
    inputHeight: document.getElementById("input-height"),
    sliderHeight: document.getElementById("slider-height"),
    predictForm: document.getElementById("predict-form"),
    submitBtn: document.getElementById("submit-btn"),
    resetBtn: document.getElementById("reset-btn"),
    presetBar: document.getElementById("preset-bar"),
    verdictEmpty: document.getElementById("verdict-empty"),
    verdictBody: document.getElementById("verdict-body"),
    verdictBanner: document.getElementById("verdict-banner"),
    verdictTitle: document.getElementById("verdict-title"),
    verdictConfidence: document.getElementById("verdict-confidence"),
    verdictSummary: document.getElementById("verdict-summary"),
    traceList: document.getElementById("trace-list"),
    adviceList: document.getElementById("advice-list"),
    matchedRuleId: document.getElementById("matched-rule-id"),
    matchedRuleText: document.getElementById("matched-rule-text"),
    matchedRuleSupport: document.getElementById("matched-rule-support"),
    viewTreeBtn: document.getElementById("view-tree-btn"),
    historyCard: document.getElementById("history-card"),
    historyList: document.getElementById("history-list"),
    clearHistoryBtn: document.getElementById("clear-history-btn"),
    treeSvg: document.getElementById("tree-svg"),
    nodeInspector: document.getElementById("node-inspector"),
    rulesList: document.getElementById("rules-list"),
    rulesEmpty: document.getElementById("rules-empty"),
    mAccuracy: document.getElementById("m-accuracy"),
    mTrain: document.getElementById("m-train"),
    mTest: document.getElementById("m-test"),
    mRaw: document.getElementById("m-raw"),
    cmTable: document.getElementById("cm-table"),
    importanceList: document.getElementById("importance-list"),
    datasetMeta: document.getElementById("dataset-meta"),
  };

  function showAlert(msg) {
    if (!msg) {
      els.globalAlert.hidden = true;
      els.globalAlert.textContent = "";
      return;
    }
    els.globalAlert.textContent = msg;
    els.globalAlert.hidden = false;
  }

  function pct(val) {
    return `${(val * 100).toFixed(1)}%`;
  }

  function switchPage(pageName) {
    document.querySelectorAll(".tab-btn").forEach((btn) => {
      const active = btn.dataset.page === pageName;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-selected", String(active));
    });
    document.querySelectorAll(".page-panel").forEach((panel) => {
      const active = panel.id === `page-${pageName}`;
      panel.classList.toggle("is-active", active);
      panel.hidden = !active;
    });
    if (pageName === "ai" && state.modelData) {
      renderTree();
    }
  }

  function setGender(val) {
    state.gender = Number(val);
    document.querySelectorAll(".gender-btn").forEach((btn) => {
      const selected = Number(btn.dataset.gender) === state.gender;
      btn.classList.toggle("is-selected", selected);
      btn.setAttribute("aria-pressed", String(selected));
    });
  }

  function buildPresets(presets) {
    els.presetBar.innerHTML = "";
    for (const preset of presets) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "preset-chip";
      btn.textContent = preset.label;
      btn.title = preset.description;
      btn.addEventListener("click", () => {
        setGender(preset.values.gender);
        els.inputAge.value = String(preset.values.age_months);
        els.sliderAge.value = String(preset.values.age_months);
        els.inputHeight.value = String(preset.values.height_cm);
        els.sliderHeight.value = String(preset.values.height_cm);
        runPrediction(true);
      });
      els.presetBar.appendChild(btn);
    }
  }

  function renderHistory() {
    els.historyCard.hidden = state.history.length === 0;
    els.historyList.innerHTML = "";
    state.history.forEach((item, idx) => {
      const row = document.createElement("div");
      row.className = "history-row";
      row.setAttribute("role", "button");
      row.setAttribute("tabindex", "0");
      const genderText = item.features.gender === 1 ? "Laki-laki" : "Perempuan";
      row.innerHTML = `
        <span class="tabular-nums">#${state.history.length - idx} &middot; ${genderText}, ${item.features.age_months} bln, ${item.features.height_cm} cm</span>
        <span class="status-badge sev-${item.result.severity}">${item.result.short_label.toUpperCase()} (${item.result.confidence}%)</span>
      `;
      const reload = () => {
        setGender(item.features.gender);
        els.inputAge.value = String(item.features.age_months);
        els.sliderAge.value = String(item.features.age_months);
        els.inputHeight.value = String(item.features.height_cm);
        els.sliderHeight.value = String(item.features.height_cm);
        renderPrediction(item.result, false);
      };
      row.addEventListener("click", reload);
      row.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          reload();
        }
      });
      els.historyList.appendChild(row);
    });
  }

  function renderPrediction(result, saveToHistory = true) {
    state.lastPrediction = result;
    els.verdictEmpty.hidden = true;
    els.verdictBody.hidden = false;

    els.verdictBanner.className = `verdict-banner sev-${result.severity}`;
    els.verdictTitle.textContent = result.prediction_label.toUpperCase();
    els.verdictConfidence.textContent = `${result.confidence}%`;
    els.verdictSummary.textContent = result.summary;

    els.traceList.innerHTML = "";
    for (const step of result.trace) {
      const li = document.createElement("li");
      li.className = "trace-item";
      li.innerHTML = `
        <span class="trace-num">${step.step}</span>
        <span>${step.human_reason}</span>
      `;
      els.traceList.appendChild(li);
    }

    els.adviceList.innerHTML = "";
    for (const tip of result.advice) {
      const li = document.createElement("li");
      li.textContent = tip;
      els.adviceList.appendChild(li);
    }

    els.matchedRuleId.textContent = result.rule_id || "-";
    els.matchedRuleText.textContent = result.rule_text;
    els.matchedRuleSupport.textContent = `Didukung ${result.leaf_samples} data balita serupa pada data latih.`;

    if (saveToHistory && result.input_features) {
      state.history.unshift({ features: result.input_features, result });
      if (state.history.length > 6) state.history.pop();
      renderHistory();
    }

    renderRules();
    renderTree();
  }

  function renderTree() {
    if (!state.modelData) return;
    const activeIds = state.lastPrediction ? state.lastPrediction.path_node_ids : [];
    const critName = state.criterion === "entropy" ? "Entropy" : "Gini";
    window.renderDecisionTree(els.treeSvg, state.modelData.tree, activeIds, (node) => {
      const role = node.is_leaf
        ? `Simpul Daun (${node.rule_id}) &rarr; <strong>${node.short_label.toUpperCase()}</strong> (${node.confidence}%)`
        : `Cabang: <strong>${node.feature_label} ≤ ${node.threshold}</strong> (Gain: ${node.gain})`;
      els.nodeInspector.innerHTML = `
        <strong>Simpul #${node.id}</strong> (Level ${node.depth}) &middot; ${role} &middot;
        Sampel: <strong>${node.samples} balita</strong> &middot; ${critName}: <strong>${node.impurity}</strong>
      `;
    });
  }

  function renderRules() {
    if (!state.modelData) return;
    const activeRuleId = state.lastPrediction ? state.lastPrediction.rule_id : null;
    const filtered = state.modelData.rules.filter(
      (r) => state.ruleFilter === "all" || r.prediction === state.ruleFilter
    );

    els.rulesList.innerHTML = "";
    els.rulesEmpty.hidden = filtered.length > 0;

    for (const rule of filtered) {
      const isActive = rule.id === activeRuleId;
      const row = document.createElement("article");
      row.className = `rule-row${isActive ? " is-highlighted" : ""}`;
      row.innerHTML = `
        <div class="rule-row-left">
          <span class="mono-tag">${rule.id}</span>
          <code class="rule-code">${rule.rule_text}</code>
        </div>
        <div class="rule-row-meta tabular-nums">
          <span class="status-badge sev-${rule.severity}">${rule.short_label}</span>
          <span>${rule.confidence}% (${rule.support} data)</span>
        </div>
      `;
      els.rulesList.appendChild(row);
    }
  }

  function renderEvaluation() {
    const { metrics, dataset } = state.modelData;
    els.mAccuracy.textContent = pct(metrics.accuracy);
    els.mTrain.textContent = dataset.train_samples.toLocaleString("id-ID");
    els.mTest.textContent = dataset.test_samples.toLocaleString("id-ID");
    els.mRaw.textContent = dataset.total_raw.toLocaleString("id-ID");

    const names = metrics.label_names;
    const matrix = metrics.confusion_matrix;
    let html = `<thead><tr><th>Aktual \\ Prediksi</th>${names.map((n) => `<th>${n}</th>`).join("")}</tr></thead><tbody>`;
    matrix.forEach((row, rIdx) => {
      html += `<tr><th>${names[rIdx]}</th>`;
      row.forEach((val, cIdx) => {
        const cls = rIdx === cIdx ? "cm-diag" : "";
        html += `<td class="${cls} tabular-nums">${val}</td>`;
      });
      html += "</tr>";
    });
    html += "</tbody>";
    els.cmTable.innerHTML = html;

    els.importanceList.innerHTML = "";
    for (const item of metrics.feature_importance) {
      const div = document.createElement("div");
      div.innerHTML = `
        <div class="imp-head"><span>${item.label}</span><span class="tabular-nums">${item.score}%</span></div>
        <div class="imp-track"><div class="imp-fill" style="width:${item.score}%"></div></div>
      `;
      els.importanceList.appendChild(div);
    }

    els.datasetMeta.innerHTML = `
      <div><dt>Dataset</dt><dd>${dataset.source_name}</dd></div>
      <div><dt>Sumber &amp; Standar</dt><dd>${dataset.source_authors}</dd></div>
      <div><dt>Tautan Repositori</dt><dd><a href="${dataset.source_url}" target="_blank" rel="noopener noreferrer">github.com/sains-data/Stunting_MLOps</a></dd></div>
    `;
  }

  async function loadModel(shouldRePredict = false) {
    showAlert("");
    try {
      const res = await fetch(
        `/api/model?max_depth=${state.maxDepth}&criterion=${state.criterion}`
      );
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Gagal memuat model.");

      const firstLoad = !state.modelData;
      state.modelData = data;
      els.headerAccuracy.textContent = pct(data.metrics.accuracy);
      els.tabRuleCount.textContent = `${data.rule_count} aturan`;

      if (firstLoad) {
        buildPresets(data.presets);
      }

      renderEvaluation();
      renderRules();
      renderTree();

      if (shouldRePredict && state.lastPrediction) {
        await runPrediction(false);
      }
    } catch (err) {
      showAlert(err.message || "Gagal terhubung ke server lokal.");
    }
  }

  async function runPrediction(saveToHistory = true) {
    showAlert("");
    els.submitBtn.disabled = true;
    try {
      const features = {
        gender: state.gender,
        age_months: Number(els.inputAge.value),
        height_cm: Number(els.inputHeight.value),
      };
      const res = await fetch("/api/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          features,
          max_depth: state.maxDepth,
          criterion: state.criterion,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Data balita tidak valid.");
      renderPrediction(data, saveToHistory);
    } catch (err) {
      showAlert(err.message || "Terjadi kesalahan saat memproses pengecekan.");
    } finally {
      els.submitBtn.disabled = false;
    }
  }

  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchPage(btn.dataset.page));
  });

  document.querySelectorAll(".gender-btn").forEach((btn) => {
    btn.addEventListener("click", () => setGender(btn.dataset.gender));
  });

  els.inputAge.addEventListener("input", () => {
    els.sliderAge.value = els.inputAge.value;
  });
  els.sliderAge.addEventListener("input", () => {
    els.inputAge.value = els.sliderAge.value;
  });

  els.inputHeight.addEventListener("input", () => {
    els.sliderHeight.value = els.inputHeight.value;
  });
  els.sliderHeight.addEventListener("input", () => {
    els.inputHeight.value = els.sliderHeight.value;
  });

  els.predictForm.addEventListener("submit", (e) => {
    e.preventDefault();
    runPrediction(true);
  });

  els.resetBtn.addEventListener("click", () => {
    setGender(1);
    els.inputAge.value = "24";
    els.sliderAge.value = "24";
    els.inputHeight.value = "86";
    els.sliderHeight.value = "86";
    state.lastPrediction = null;
    els.verdictBody.hidden = true;
    els.verdictEmpty.hidden = false;
    showAlert("");
    renderRules();
    renderTree();
  });

  els.clearHistoryBtn.addEventListener("click", () => {
    state.history = [];
    renderHistory();
  });

  els.viewTreeBtn.addEventListener("click", () => switchPage("ai"));

  document.querySelectorAll("[data-criterion]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.criterion = btn.dataset.criterion;
      document.querySelectorAll("[data-criterion]").forEach((b) => {
        b.classList.toggle("is-active", b === btn);
      });
      loadModel(true);
    });
  });

  document.querySelectorAll("[data-depth]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.maxDepth = Number(btn.dataset.depth);
      document.querySelectorAll("[data-depth]").forEach((b) => {
        b.classList.toggle("is-active", b === btn);
      });
      loadModel(true);
    });
  });

  document.querySelectorAll(".filter-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.ruleFilter = btn.dataset.filter;
      document.querySelectorAll(".filter-btn").forEach((b) => {
        b.classList.toggle("is-active", b === btn);
      });
      renderRules();
    });
  });

  loadModel(false);
})();
