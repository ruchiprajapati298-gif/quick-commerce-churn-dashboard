"""
08_generate_diagrams.py
-----------------------
Generates 3 crisp academic report diagrams in outputs/diagrams/:
  - system_architecture.png  (Section 4.4)
  - uml_use_case.png         (Section 4.5)
  - pipeline_flowchart.png   (Section 4.7)
"""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, FancyArrowPatch

ROOT = Path(__file__).resolve().parent.parent
DIAG_DIR = ROOT / "outputs" / "diagrams"
DIAG_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#0A2A43"
SAP_BLUE = "#0070F2"
TEAL = "#00A3A6"
AMBER = "#E9730C"
PURPLE = "#6C5CE7"
GREEN = "#1B7F4B"
LIGHT = "#F4F7FB"


def draw_box(ax, x, y, w, h, title, body, color):
    box = FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
        facecolor=color, edgecolor="white", linewidth=1.8
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h * 0.68, title, ha="center", va="center",
            color="white", fontsize=10.5, fontweight="bold")
    ax.text(x + w / 2, y + h * 0.32, body, ha="center", va="center",
            color="#EEF6FF", fontsize=8.3)


def arrow(ax, x1, y1, x2, y2, color=NAVY):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=15,
                        linewidth=1.8, color=color)
    ax.add_patch(a)


def make_architecture():
    fig, ax = plt.subplots(figsize=(11.5, 4.6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5); ax.axis("off")
    ax.text(6.0, 4.55, "End-to-End System Architecture — Quick-Commerce Churn & Retention",
            ha="center", va="center", fontsize=13, fontweight="bold", color=NAVY)

    specs = [
        (0.3, 1.5, 1.95, 2.2, "1. Data Sources", "dim_customer\ndim_product\nfact_orders\nfact_campaigns", NAVY),
        (2.65, 1.5, 1.95, 2.2, "2. SQL Warehouse", "SQLite Star Schema\nvw_orders_enriched\nvw_customer_360\nCohort & RFM SQL", SAP_BLUE),
        (5.0, 1.5, 1.95, 2.2, "3. Python ML", "Feature Eng.\n(No Leakage)\nLogReg & RF\nRisk Scoring", TEAL),
        (7.35, 1.5, 1.95, 2.2, "4. BI & Planning", "SAP Analytics Cloud\nExcel Simulator\nStreamlit App\nROI What-If", AMBER),
        (9.7, 1.5, 1.95, 2.2, "5. GenAI Layer", "5 Risk Segments\nWhatsApp / Push\nEmail Copy\nAction Playbook", PURPLE),
    ]
    for s in specs:
        draw_box(ax, *s)
    for i in range(4):
        x1 = specs[i][0] + specs[i][2] + 0.03
        x2 = specs[i + 1][0] - 0.03
        arrow(ax, x1, 2.6, x2, 2.6)

    # Bottom governance bar
    gov = FancyBboxPatch((0.3, 0.45), 11.35, 0.65, boxstyle="round,pad=0.02,rounding_size=0.1",
                         facecolor=LIGHT, edgecolor=SAP_BLUE, linewidth=1.2)
    ax.add_patch(gov)
    ax.text(6.0, 0.77, "Cross-Cutting Layer:  Data Quality Checks  •  Reproducible Scripts (01–09)  •  Git Version Control  •  Executive PDF/PPTX Reporting",
            ha="center", va="center", fontsize=8.8, color=NAVY, fontweight="bold")
    plt.tight_layout()
    fig.savefig(DIAG_DIR / "system_architecture.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def make_uml_use_case():
    fig, ax = plt.subplots(figsize=(11.0, 5.8))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6.8); ax.axis("off")
    ax.text(6.0, 6.45, "UML Use Case Diagram — Quick-Commerce Churn & Retention System",
            ha="center", va="center", fontsize=13, fontweight="bold", color=NAVY)

    # System boundary
    bnd = FancyBboxPatch((2.6, 0.45), 6.8, 5.55, boxstyle="round,pad=0.04,rounding_size=0.18",
                         facecolor="#F8FAFD", edgecolor=SAP_BLUE, linewidth=2.0)
    ax.add_patch(bnd)
    ax.text(6.0, 5.72, "<<System>> Churn & Retention Analytics Platform",
            ha="center", va="center", fontsize=9.8, fontweight="bold", color=SAP_BLUE)

    use_cases = [
        (6.0, 4.95, "Ingest & Clean Order Data"),
        (6.0, 4.10, "Compute Cohort Retention & RFM"),
        (6.0, 3.25, "Train & Run ML Churn Model"),
        (6.0, 2.40, "Drill Down by City Tier & UPI/COD"),
        (6.0, 1.55, "Simulate Retention Campaign Budget"),
        (6.0, 0.82, "Generate GenAI Win-Back Copy"),
    ]
    for cx, cy, lbl in use_cases:
        el = Ellipse((cx, cy), 4.9, 0.62, facecolor="white", edgecolor=NAVY, linewidth=1.4)
        ax.add_patch(el)
        ax.text(cx, cy, lbl, ha="center", va="center", fontsize=9.0, color=NAVY, fontweight="bold")

    def draw_actor(x, y, label):
        # Stick figure
        ax.add_patch(Ellipse((x, y + 0.55), 0.36, 0.36, facecolor="#EBF3FE", edgecolor=NAVY, lw=1.6))
        ax.plot([x, x], [y + 0.37, y - 0.15], color=NAVY, lw=1.6)
        ax.plot([x - 0.25, x + 0.25], [y + 0.18, y + 0.18], color=NAVY, lw=1.6)
        ax.plot([x, x - 0.22], [y - 0.15, y - 0.55], color=NAVY, lw=1.6)
        ax.plot([x, x + 0.22], [y - 0.15, y - 0.55], color=NAVY, lw=1.6)
        ax.text(x, y - 0.82, label, ha="center", va="center", fontsize=9.2, fontweight="bold", color=NAVY)

    # Left actors
    draw_actor(1.05, 4.1, "Data Analyst")
    draw_actor(1.05, 1.9, "ML Engineer")
    # Right actors
    draw_actor(10.95, 4.1, "Ops Manager")
    draw_actor(10.95, 1.9, "Marketing Lead")

    # Associations
    for uy in [4.95, 4.10, 2.40]:
        ax.plot([1.35, 3.55], [4.2, uy], color="#5B738B", lw=1.1)
    for uy in [4.95, 3.25]:
        ax.plot([1.35, 3.55], [2.0, uy], color="#5B738B", lw=1.1)
    for uy in [4.10, 2.40]:
        ax.plot([10.65, 8.45], [4.2, uy], color="#5B738B", lw=1.1)
    for uy in [2.40, 1.55, 0.82]:
        ax.plot([10.65, 8.45], [2.0, uy], color="#5B738B", lw=1.1)

    plt.tight_layout()
    fig.savefig(DIAG_DIR / "uml_use_case.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def make_flowchart():
    fig, ax = plt.subplots(figsize=(11.5, 4.1))
    ax.set_xlim(0, 12.6); ax.set_ylim(0, 4.3); ax.axis("off")
    ax.text(6.3, 3.9, "Processing Flowchart — Data Pipeline & Churn Intervention Loop",
            ha="center", va="center", fontsize=13, fontweight="bold", color=NAVY)

    steps = [
        (0.25, 1.6, 1.75, 1.5, "START\nRaw CSVs", "4,000 Cust.\n28,649 Orders", NAVY),
        (2.3, 1.6, 1.75, 1.5, "ETL & SQLite\nStar Schema", "Views &\nIndexes", SAP_BLUE),
        (4.35, 1.6, 1.75, 1.5, "Cohorts &\nRFM SQL", "M0–M6 &\nNTILE(4)", TEAL),
        (6.4, 1.6, 1.75, 1.5, "ML Churn\nScoring", "LogReg vs RF\n(AUC 0.764)", GREEN),
        (8.45, 1.6, 1.75, 1.5, "Risk Segment\n& ROI Plan", "SAC / Excel\nBudget Sim.", AMBER),
        (10.5, 1.6, 1.85, 1.5, "GenAI Copy\n& Win-Back", "WhatsApp /\nPush / Email", PURPLE),
    ]
    for s in steps:
        draw_box(ax, *s)
    for i in range(5):
        arrow(ax, steps[i][0] + steps[i][2] + 0.02, 2.35, steps[i + 1][0] - 0.02, 2.35)

    # Clean bottom orthogonal feedback loop arrow below the boxes
    y_bot = 1.56
    y_loop = 1.00
    ax.plot([11.42, 11.42, 1.12], [y_bot, y_loop, y_loop],
            color=SAP_BLUE, linestyle="--", linewidth=1.7)
    fb = FancyArrowPatch((1.12, y_loop), (1.12, y_bot),
                         arrowstyle="-|>", mutation_scale=15,
                         linewidth=1.7, linestyle="--", color=SAP_BLUE)
    ax.add_patch(fb)
    ax.text(6.3, 0.55, "Continuous Feedback Loop: Retained Customers & Campaign Outcomes Feed Next Monthly Cohort Refresh",
            ha="center", va="center", fontsize=8.8, style="italic", color=SAP_BLUE, fontweight="bold")
    plt.tight_layout()
    fig.savefig(DIAG_DIR / "pipeline_flowchart.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    make_architecture()
    make_uml_use_case()
    make_flowchart()
    print(f"Saved 3 diagrams -> {DIAG_DIR}")


if __name__ == "__main__":
    main()
