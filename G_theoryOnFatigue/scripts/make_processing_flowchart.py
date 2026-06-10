from __future__ import annotations

from pathlib import Path
from textwrap import fill

import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


PROJECT_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = PROJECT_DIR.parent
PROJECT_FIG_DIR = PROJECT_DIR / "figures"
Analysis_FIG_DIR = ROOT_DIR / "Analysis" / "03_graph_paper" / "figures"
FONT_PATH = Path(r"C:\Windows\Fonts\simhei.ttf")


COLORS = {
    "input": "#EAF2FB",
    "process": "#EEF6EF",
    "analysis": "#FFF4E8",
    "validation": "#F3F4F6",
    "stroke": "#334155",
    "arrow": "#475569",
    "title": "#111827",
    "muted": "#64748B",
}


def font(size: float, weight: str = "normal") -> FontProperties:
    if FONT_PATH.exists():
        return FontProperties(fname=str(FONT_PATH), size=size, weight=weight)
    return FontProperties(size=size, weight=weight)


def ensure_dirs() -> None:
    PROJECT_FIG_DIR.mkdir(parents=True, exist_ok=True)
    Analysis_FIG_DIR.mkdir(parents=True, exist_ok=True)


def wrap_text(text: str, width: int) -> str:
    return "\n".join(
        fill(part, width=width, break_long_words=False, break_on_hyphens=False)
        for part in text.split("\n")
    )


def add_box(
    ax,
    xy: tuple[float, float],
    size: tuple[float, float],
    title: str,
    body: str,
    facecolor: str,
    title_size: float = 9.8,
    body_size: float = 7.5,
    body_width: int = 18,
) -> None:
    x, y = xy
    w, h = size
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.012,rounding_size=0.035",
        linewidth=1.25,
        edgecolor=COLORS["stroke"],
        facecolor=facecolor,
        zorder=2,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2,
        y + h - 0.20,
        title,
        ha="center",
        va="top",
        color=COLORS["title"],
        fontproperties=font(title_size, "bold"),
        zorder=3,
    )
    ax.text(
        x + w / 2,
        y + h * 0.40,
        wrap_text(body, body_width),
        ha="center",
        va="center",
        color="#1F2937",
        fontproperties=font(body_size),
        linespacing=1.22,
        zorder=3,
    )


def add_arrow(
    ax,
    start: tuple[float, float],
    end: tuple[float, float],
    rad: float = 0.0,
    label: str | None = None,
    label_offset: tuple[float, float] = (0, 0),
) -> None:
    arrow = FancyArrowPatch(
        start,
        end,
        arrowstyle="-|>",
        mutation_scale=14,
        linewidth=1.35,
        color=COLORS["arrow"],
        connectionstyle=f"arc3,rad={rad}",
        zorder=1,
    )
    ax.add_patch(arrow)
    if label:
        mx = (start[0] + end[0]) / 2 + label_offset[0]
        my = (start[1] + end[1]) / 2 + label_offset[1]
        ax.text(
            mx,
            my,
            label,
            ha="center",
            va="center",
            color=COLORS["muted"],
            fontproperties=font(7.4),
            zorder=3,
        )


def save(fig: plt.Figure, stem: str) -> list[Path]:
    paths = []
    for out_dir in [PROJECT_FIG_DIR, Analysis_FIG_DIR]:
        for suffix in [".png", ".svg", ".pdf"]:
            path = out_dir / f"{stem}{suffix}"
            kwargs = {"bbox_inches": "tight", "pad_inches": 0.08}
            if suffix == ".png":
                kwargs["dpi"] = 450
            fig.savefig(path, **kwargs)
            paths.append(path)
    plt.close(fig)
    return paths


def replace_section(text: str, heading: str, section: str) -> str:
    marker = f"\n## {heading}\n\n"
    start = text.find(marker)
    if start == -1:
        if not text.endswith("\n"):
            text += "\n"
        return text + marker.lstrip("\n") + section.strip() + "\n"

    next_start = text.find("\n## ", start + len(marker))
    if next_start == -1:
        return text[: start + len(marker)] + section.strip() + "\n"
    return text[: start + len(marker)] + section.strip() + "\n" + text[next_start:]


def write_manifest(paths: list[Path]) -> None:
    caption = (
        "图 X. 基于图论的 EEG 数据处理流程。首先依据行为任务时间锚点确定 "
        "R3 结束至 R4 开始的恢复窗口，并结合 EEG 覆盖率筛选配对主分析被试；"
        "随后将 EEG 切分为 30 s clean epoch，计算 wPLI/debiased wPLI 功能连接，"
        "构建通道级图并汇总脑区边；最后进行配对比较、固定节点和密度阈值敏感性分析，"
        "并与行为恢复量进行探索性耦合。"
    )
    for out_dir in [PROJECT_FIG_DIR, Analysis_FIG_DIR]:
        manifest = out_dir / "figure_manifest.md"
        existing = manifest.read_text(encoding="utf-8-sig") if manifest.exists() else "# Graph Theory Figure Manifest\n\n"
        if "processing_workflow_graph_theory_eeg" not in existing:
            existing += (
                "\n### `processing_workflow_graph_theory_eeg`\n\n"
                "Publication-ready data processing workflow for the graph-theory EEG analysis.\n\n"
            )
            for path in paths:
                if path.parent == out_dir:
                    existing += f"- {path.suffix.upper().lstrip('.')}: `{path}`\n"
            manifest.write_text(existing + "\n", encoding="utf-8-sig")

        captions = out_dir / "figure_captions_zh.md"
        cap_existing = captions.read_text(encoding="utf-8-sig") if captions.exists() else "# 图论分析图表建议图注\n\n"
        cap_existing = replace_section(
            cap_existing,
            "processing_workflow_graph_theory_eeg",
            caption,
        )
        captions.write_text(cap_existing, encoding="utf-8-sig")


def main() -> None:
    ensure_dirs()
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
            "svg.fonttype": "path",
            "pdf.fonttype": 42,
        }
    )

    fig, ax = plt.subplots(figsize=(11.2, 7.4))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")

    ax.text(
        6,
        7.62,
        "基于图论的 EEG 数据处理流程",
        ha="center",
        va="center",
        color=COLORS["title"],
        fontproperties=font(18, "bold"),
    )
    ax.text(
        6,
        7.25,
        "从行为时间锚点到功能连接、图论指标、稳健性检验与行为耦合",
        ha="center",
        va="center",
        color=COLORS["muted"],
        fontproperties=font(9.5),
    )

    box_w = 2.02
    box_h = 1.18
    y_top = 5.58
    y_bottom = 3.15
    xs = [0.45, 2.73, 5.01, 7.29, 9.57]

    top_boxes = [
        ("原始资料", "行为 JSONL\nBrainVision EEG\n面部特征摘要", COLORS["input"]),
        ("时间锚点", "R1-R4 阶段\n恢复窗口\nR3 结束 -> R4 开始", COLORS["input"]),
        ("预处理与切段", "覆盖率筛选\n5 名配对被试\n30 s clean epoch", COLORS["process"]),
        ("功能连接", "theta / alpha / beta\nwPLI / dwPLI\n通道连接矩阵", COLORS["process"]),
        ("图论指标", "全局/局部效率\n路径长度\n节点强度", COLORS["analysis"]),
    ]

    for x, (title, body, color) in zip(xs, top_boxes):
        add_box(ax, (x, y_top), (box_w, box_h), title, body, color)

    for i in range(len(xs) - 1):
        add_arrow(
            ax,
            (xs[i] + box_w, y_top + box_h / 2),
            (xs[i + 1], y_top + box_h / 2),
        )

    bottom_boxes = [
        ("脑区与配对汇总", "脑区边/session 均值\nexercise-rest delta\n方向一致性", COLORS["analysis"]),
        ("稳健性检验", "fixed-node\n密度 0.15-0.30\nwPLI 对照", COLORS["validation"]),
        ("行为耦合", "PVT / Stroop\n1-back\n探索性相关", COLORS["validation"]),
        ("论文输出", "结果表\n流程图与图论图表\n谨慎解释", COLORS["validation"]),
    ]
    bottom_xs = [1.05, 3.9, 6.75, 9.6]
    bottom_w = 2.0
    for x, (title, body, color) in zip(bottom_xs, bottom_boxes):
        add_box(ax, (x, y_bottom), (bottom_w, box_h), title, body, color)

    add_arrow(
        ax,
        (xs[-1] + box_w / 2, y_top - 0.05),
        (bottom_xs[0] + bottom_w / 2, y_bottom + box_h),
        rad=0.18,
        label="图指标进入汇总",
        label_offset=(-0.12, 0.08),
    )
    for i in range(len(bottom_xs) - 1):
        add_arrow(
            ax,
            (bottom_xs[i] + bottom_w, y_bottom + box_h / 2),
            (bottom_xs[i + 1], y_bottom + box_h / 2),
        )

    note_y = 0.92
    note_h = 0.92
    note_boxes = [
        (
            0.65,
            "分析对象",
            "5 名配对主分析被试\nR3 结束 -> R4 开始恢复窗口",
        ),
        (
            4.42,
            "质量控制",
            "覆盖率筛选与 clean epoch\n固定节点和密度阈值敏感性分析",
        ),
        (
            8.2,
            "解释边界",
            "探索性图论分析\n不做分类模型或强显著性结论",
        ),
    ]
    for x, title, body in note_boxes:
        add_box(
            ax,
            (x, note_y),
            (3.15, note_h),
            title,
            body,
            "#FFFFFF",
            title_size=9.4,
            body_size=7.4,
            body_width=20,
        )

    paths = save(fig, "processing_workflow_graph_theory_eeg")
    write_manifest(paths)


if __name__ == "__main__":
    main()

