(() => {
  const SVG_NS = "http://www.w3.org/2000/svg";

  function el(tag, attrs = {}, text = "") {
    const node = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      node.setAttribute(k, String(v));
    }
    if (text) node.textContent = text;
    return node;
  }

  function renderDecisionTree(svgEl, root, activeNodeIds = [], onSelectNode = () => {}) {
    while (svgEl.firstChild) svgEl.removeChild(svgEl.firstChild);
    if (!root || typeof root.id !== "number") return;

    const activeSet = new Set(activeNodeIds);
    const NODE_W = 148;
    const NODE_H = 56;
    const LEVEL_H = 114;
    const LEAF_GAP = 166;
    const PAD_X = 32;
    const PAD_Y = 24;

    let leafCursor = 0;
    let maxDepth = 0;

    function layout(node) {
      maxDepth = Math.max(maxDepth, node.depth);
      if (node.is_leaf || (!node.left && !node.right)) {
        const x = PAD_X + leafCursor * LEAF_GAP + NODE_W / 2;
        leafCursor += 1;
        return { node, x, y: PAD_Y + node.depth * LEVEL_H, left: null, right: null };
      }
      const leftPos = node.left ? layout(node.left) : null;
      const rightPos = node.right ? layout(node.right) : null;
      const x =
        leftPos && rightPos
          ? (leftPos.x + rightPos.x) / 2
          : (leftPos || rightPos).x;
      return { node, x, y: PAD_Y + node.depth * LEVEL_H, left: leftPos, right: rightPos };
    }

    const positioned = layout(root);
    const width = Math.max(760, PAD_X * 2 + Math.max(1, leafCursor) * LEAF_GAP);
    const height = PAD_Y * 2 + (maxDepth + 1) * LEVEL_H;

    svgEl.setAttribute("width", String(width));
    svgEl.setAttribute("height", String(height));
    svgEl.setAttribute("viewBox", `0 0 ${width} ${height}`);

    const edgesGroup = el("g");
    const nodesGroup = el("g");
    svgEl.appendChild(edgesGroup);
    svgEl.appendChild(nodesGroup);

    function draw(pos) {
      const { node, x, y, left, right } = pos;
      const children = [
        { child: left, label: node.left_label },
        { child: right, label: node.right_label },
      ];

      for (const { child, label } of children) {
        if (!child) continue;
        const isPath = activeSet.has(node.id) && activeSet.has(child.node.id);
        const startY = y + NODE_H;
        const endY = child.y;
        const midY = (startY + endY) / 2;
        const pathD = `M ${x} ${startY} L ${x} ${midY} L ${child.x} ${midY} L ${child.x} ${endY}`;

        edgesGroup.appendChild(
          el("path", {
            d: pathD,
            fill: "none",
            stroke: "#000000",
            "stroke-width": isPath ? "3.5" : "1.5",
          })
        );

        const lx = (x + child.x) / 2;
        const ly = midY;
        const shortText = label && label.length > 18 ? `${label.slice(0, 17)}…` : label || "";
        const pillW = Math.max(60, shortText.length * 6.3 + 14);
        edgesGroup.appendChild(
          el("rect", {
            x: lx - pillW / 2,
            y: ly - 10,
            width: pillW,
            height: 20,
            rx: 4,
            fill: isPath ? "#B8FF00" : "#FFFFFF",
            stroke: "#000000",
            "stroke-width": isPath ? "2" : "1.4",
          })
        );
        edgesGroup.appendChild(
          el(
            "text",
            {
              x: lx,
              y: ly + 4,
              "text-anchor": "middle",
              "font-size": "9.5",
              "font-weight": "700",
              fill: "#000000",
              "font-family": "Space Grotesk, sans-serif",
            },
            shortText
          )
        );

        draw(child);
      }

      const isActive = activeSet.has(node.id);
      let fill = "#FFFFFF";
      let textColor = "#000000";

      if (node.is_leaf) {
        if (node.severity === "critical") {
          fill = "#000000";
          textColor = "#B8FF00";
        } else if (node.severity === "warning") {
          fill = "#F4F4F2";
          textColor = "#000000";
        } else if (node.severity === "normal") {
          fill = "#B8FF00";
          textColor = "#000000";
        } else {
          fill = "#FFFFFF";
          textColor = "#000000";
        }
      } else if (isActive) {
        fill = "#B8FF00";
      }

      const g = el("g", {
        transform: `translate(${x - NODE_W / 2}, ${y})`,
        style: "cursor: pointer;",
      });

      g.appendChild(
        el("rect", {
          x: 4,
          y: 4,
          width: NODE_W,
          height: NODE_H,
          rx: 6,
          fill: "#000000",
        })
      );

      g.appendChild(
        el("rect", {
          width: NODE_W,
          height: NODE_H,
          rx: 6,
          fill,
          stroke: "#000000",
          "stroke-width": isActive ? "3" : "2",
        })
      );

      const line1 = node.is_leaf
        ? `${node.short_label.toUpperCase()} (${node.rule_id})`
        : node.feature_label;

      const line2 = node.is_leaf
        ? `${node.confidence}% · n=${node.samples}`
        : `≤ ${node.threshold} · n=${node.samples}`;

      g.appendChild(
        el(
          "text",
          {
            x: NODE_W / 2,
            y: 23,
            "text-anchor": "middle",
            "font-size": "10.5",
            "font-weight": "700",
            fill: textColor,
            "font-family": "Space Grotesk, sans-serif",
          },
          line1
        )
      );

      g.appendChild(
        el(
          "text",
          {
            x: NODE_W / 2,
            y: 42,
            "text-anchor": "middle",
            "font-size": "10",
            "font-weight": "600",
            fill: node.severity === "critical" && node.is_leaf ? "#FFFFFF" : "#000000",
            "font-family": "JetBrains Mono, monospace",
          },
          line2
        )
      );

      g.addEventListener("click", () => onSelectNode(node));
      nodesGroup.appendChild(g);
    }

    draw(positioned);
  }

  window.renderDecisionTree = renderDecisionTree;
})();
