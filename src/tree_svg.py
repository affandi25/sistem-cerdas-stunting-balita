from __future__ import annotations

from html import escape


def render_tree_svg(root: dict, active_node_ids: list[int] | None = None) -> str:
    if not root or "id" not in root:
        return ""

    active_set = set(active_node_ids or [])
    node_w = 148
    node_h = 56
    level_h = 112
    leaf_gap = 166
    pad_x = 32
    pad_y = 24

    leaf_cursor = 0
    max_depth = 0

    def layout(node: dict) -> dict:
        nonlocal leaf_cursor, max_depth
        max_depth = max(max_depth, node["depth"])
        if node["is_leaf"] or (not node.get("left") and not node.get("right")):
            x = pad_x + leaf_cursor * leaf_gap + node_w / 2
            leaf_cursor += 1
            return {
                "node": node,
                "x": x,
                "y": pad_y + node["depth"] * level_h,
                "left": None,
                "right": None,
            }
        left_pos = layout(node["left"]) if node.get("left") else None
        right_pos = layout(node["right"]) if node.get("right") else None
        if left_pos and right_pos:
            x = (left_pos["x"] + right_pos["x"]) / 2
        else:
            x = (left_pos or right_pos)["x"]
        return {
            "node": node,
            "x": x,
            "y": pad_y + node["depth"] * level_h,
            "left": left_pos,
            "right": right_pos,
        }

    positioned = layout(root)
    width = max(760, int(pad_x * 2 + max(1, leaf_cursor) * leaf_gap))
    height = int(pad_y * 2 + (max_depth + 1) * level_h)

    edges: list[str] = []
    nodes: list[str] = []

    def draw(pos: dict) -> None:
        node = pos["node"]
        x, y = pos["x"], pos["y"]
        for child_key, label_key in (("left", "left_label"), ("right", "right_label")):
            child = pos[child_key]
            if not child:
                continue
            is_path = node["id"] in active_set and child["node"]["id"] in active_set
            start_y = y + node_h
            end_y = child["y"]
            mid_y = (start_y + end_y) / 2
            stroke_w = "3.5" if is_path else "1.5"
            edges.append(
                f'<path d="M {x} {start_y} L {x} {mid_y} L {child["x"]} {mid_y} L {child["x"]} {end_y}" '
                f'fill="none" stroke="#000000" stroke-width="{stroke_w}"/>'
            )

            raw_label = node.get(label_key, "")
            short_label = raw_label[:17] + "…" if len(raw_label) > 18 else raw_label
            lx = (x + child["x"]) / 2
            ly = mid_y
            pill_w = max(60, len(short_label) * 6.3 + 14)
            pill_fill = "#B8FF00" if is_path else "#FFFFFF"
            pill_sw = "2" if is_path else "1.4"
            edges.append(
                f'<rect x="{lx - pill_w / 2:.1f}" y="{ly - 10:.1f}" width="{pill_w:.1f}" height="20" '
                f'rx="4" fill="{pill_fill}" stroke="#000000" stroke-width="{pill_sw}"/>'
                f'<text x="{lx:.1f}" y="{ly + 4:.1f}" text-anchor="middle" font-size="9.5" '
                f'font-weight="700" fill="#000000" font-family="Space Grotesk, sans-serif">'
                f'{escape(short_label)}</text>'
            )
            draw(child)

        is_active = node["id"] in active_set
        fill = "#FFFFFF"
        text_color = "#000000"
        sub_color = "#000000"

        if node["is_leaf"]:
            sev = node.get("severity")
            if sev == "critical":
                fill, text_color, sub_color = "#000000", "#B8FF00", "#FFFFFF"
            elif sev == "warning":
                fill = "#F4F4F2"
            elif sev == "normal":
                fill = "#B8FF00"
        elif is_active:
            fill = "#B8FF00"

        line1 = (
            f'{node["short_label"].upper()} ({node["rule_id"]})'
            if node["is_leaf"]
            else node["feature_label"]
        )
        line2 = (
            f'{node["confidence"]}% · n={node["samples"]}'
            if node["is_leaf"]
            else f'≤ {node["threshold"]} · n={node["samples"]}'
        )
        sw = "3" if is_active else "2"
        tx = x - node_w / 2
        nodes.append(
            f'<g transform="translate({tx:.1f},{y:.1f})">'
            f'<rect x="4" y="4" width="{node_w}" height="{node_h}" rx="6" fill="#000000"/>'
            f'<rect width="{node_w}" height="{node_h}" rx="6" fill="{fill}" stroke="#000000" stroke-width="{sw}"/>'
            f'<text x="{node_w / 2}" y="23" text-anchor="middle" font-size="10.5" font-weight="700" '
            f'fill="{text_color}" font-family="Space Grotesk, sans-serif">{escape(line1)}</text>'
            f'<text x="{node_w / 2}" y="42" text-anchor="middle" font-size="10" font-weight="600" '
            f'fill="{sub_color}" font-family="JetBrains Mono, monospace">{escape(line2)}</text>'
            f"</g>"
        )

    draw(positioned)
    return (
        f'<div style="overflow-x:auto;border:2.5px solid #000;border-radius:8px;'
        f'background:#FFF;padding:16px;">'
        f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'xmlns="http://www.w3.org/2000/svg">{"".join(edges)}{"".join(nodes)}</svg></div>'
    )
