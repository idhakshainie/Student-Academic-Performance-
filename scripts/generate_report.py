"""Generate the 5-page COM4303 Assignment 3 PDF report from verified notebook results."""

import json
import os
from pathlib import Path
from pypdf import PdfReader

BASE_DIR = Path(__file__).resolve().parent.parent
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def build_styles():
    base = getSampleStyleSheet()
    navy = colors.HexColor("#1B365D")
    accent = colors.HexColor("#2E86AB")
    dark_text = colors.HexColor("#1F2933")
    muted = colors.HexColor("#52606D")

    styles = {
        "title": ParagraphStyle(
            "ReportTitle",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=15,
            leading=18.5,
            textColor=colors.white,
            alignment=TA_LEFT,
            spaceAfter=3,
        ),
        "subtitle": ParagraphStyle(
            "ReportSubtitle",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=11,
            textColor=colors.HexColor("#E0ECF8"),
            alignment=TA_LEFT,
        ),
        "h1": ParagraphStyle(
            "Heading1Custom",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=11.5,
            leading=14,
            textColor=navy,
            spaceBefore=5,
            spaceAfter=3,
        ),
        "h2": ParagraphStyle(
            "Heading2Custom",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=9.5,
            leading=11.5,
            textColor=accent,
            spaceBefore=4,
            spaceAfter=2,
        ),
        "body": ParagraphStyle(
            "BodyCustom",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.6,
            leading=11.3,
            textColor=dark_text,
            alignment=TA_JUSTIFY,
            spaceAfter=3,
        ),
        "bullet": ParagraphStyle(
            "BulletCustom",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.4,
            leading=10.9,
            textColor=dark_text,
            leftIndent=10,
            firstLineIndent=-7,
            spaceAfter=2,
        ),
        "caption": ParagraphStyle(
            "CaptionCustom",
            parent=base["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=7.4,
            leading=9.2,
            textColor=muted,
            alignment=TA_CENTER,
            spaceBefore=1,
            spaceAfter=3,
        ),
        "code": ParagraphStyle(
            "CodeCustom",
            fontName="Courier",
            fontSize=6.8,
            leading=8.6,
            textColor=colors.HexColor("#102A43"),
        ),
        "table_hdr": ParagraphStyle(
            "TableHdr",
            fontName="Helvetica-Bold",
            fontSize=7.8,
            leading=9.5,
            textColor=colors.white,
            alignment=TA_CENTER,
        ),
        "table_cell": ParagraphStyle(
            "TableCell",
            fontName="Helvetica",
            fontSize=7.8,
            leading=9.5,
            textColor=dark_text,
            alignment=TA_LEFT,
        ),
        "table_num": ParagraphStyle(
            "TableNum",
            fontName="Helvetica",
            fontSize=7.8,
            leading=9.5,
            textColor=dark_text,
            alignment=TA_CENTER,
        ),
        "rq_box": ParagraphStyle(
            "RQBox",
            fontName="Helvetica-BoldOblique",
            fontSize=8.7,
            leading=11.5,
            textColor=navy,
            alignment=TA_LEFT,
        ),
        "ref": ParagraphStyle(
            "RefCustom",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.8,
            leading=10.2,
            textColor=dark_text,
            leftIndent=12,
            firstLineIndent=-12,
            spaceAfter=2.5,
        ),
    }
    return styles, navy, accent


def draw_header_footer(canvas, doc):
    canvas.saveState()
    page_num = canvas.getPageNumber()
    width, height = A4
    canvas.setStrokeColor(colors.HexColor("#CBD2D9"))
    canvas.setLineWidth(0.5)
    canvas.line(14 * mm, 12 * mm, width - 14 * mm, 12 * mm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(colors.HexColor("#52606D"))
    canvas.drawString(14 * mm, 8.2 * mm, "COM4303 Data Science – Assignment 3 | Student Academic Performance Prediction")
    canvas.drawRightString(width - 14 * mm, 8.2 * mm, f"Page {page_num} of 5")
    canvas.restoreState()


def make_code_box(code_text, styles, col_width):
    pre = Preformatted(code_text.strip(), styles["code"])
    tbl = Table([[pre]], colWidths=[col_width])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F4F7FA")),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#BCCCDC")),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return tbl


def make_styled_table(headers, rows, col_widths, styles, navy, center_cols=None):
    center_cols = set(center_cols or [])
    data = [[Paragraph(h, styles["table_hdr"]) for h in headers]]
    for row in rows:
        formatted = []
        for idx, val in enumerate(row):
            st = styles["table_num"] if idx in center_cols else styles["table_cell"]
            formatted.append(Paragraph(str(val), st))
        data.append(formatted)
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), navy),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD2D9")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    return tbl


def generate_pdf():
    metrics_path = BASE_DIR / "results" / "metrics_summary.json"
    with open(metrics_path, "r", encoding="utf-8") as f:
        m = json.load(f)

    report_dir = BASE_DIR / "report"
    os.makedirs(report_dir, exist_ok=True)
    out_path = str(report_dir / "COM4303_Assignment3_Report.pdf")

    margin_x = 14 * mm
    doc = SimpleDocTemplate(
        out_path,
        pagesize=A4,
        leftMargin=margin_x,
        rightMargin=margin_x,
        topMargin=12 * mm,
        bottomMargin=15 * mm,
        title="COM4303 Assignment 3 - Student Academic Performance Analysis",
        author="Dhakshainie Ilangovan",
    )
    content_w = A4[0] - 2 * margin_x
    styles, navy, accent = build_styles()
    story = []

    # =========================================================================
    # PAGE 1: TITLE BANNER, OVERVIEW & SECTION 1 (PROBLEM FORMULATION)
    # =========================================================================
    banner_content = [
        [Paragraph("Student Academic Performance Analysis and Prediction Using Machine Learning", styles["title"])],
        [Paragraph(
            "COM4303 Data Science – Assignment 3 (Mini Data Science Project) | Faculty of Computer Science and Engineering | "
            "4th Year 1st Semester | Author: Dhakshainie Ilangovan | Submission Date: December 2026",
            styles["subtitle"],
        )],
    ]
    banner = Table(banner_content, colWidths=[content_w])
    banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), navy),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, 0), 8),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
                ("TOPPADDING", (0, 1), (-1, 1), 1),
                ("BOTTOMPADDING", (0, 1), (-1, 1), 7),
            ]
        )
    )
    story.append(banner)
    story.append(Spacer(1, 5))

    overview_rows = [
        ["Domain & Problem Type", "Education Domain | Supervised Binary Classification (Passing vs. At Risk of Failing)"],
        ["Dataset & Sample Size", f"UCI Student Performance (data/student-por.csv): {m['dataset_rows']} students, {m['dataset_cols']} attributes"],
        ["Target & Leakage Control", "academic_status = 1 if G3 < 10 else 0 (G1 and G2 strictly excluded from features)"],
        ["Models & Validation", "Majority Baseline, Logistic Regression, Decision Tree, Random Forest | Stratified 80/20 & 5-Fold CV"],
    ]
    story.append(make_styled_table(["Project Dimension", "Specification"], overview_rows, [content_w * 0.28, content_w * 0.72], styles, navy))
    story.append(Spacer(1, 4))

    story.append(Paragraph("1. Problem Formulation", styles["h1"]))

    story.append(Paragraph("1.1 Background and Main Problem", styles["h2"]))
    story.append(Paragraph(
        "Academic achievement strongly shapes secondary students' progression toward higher education and career opportunities. "
        "However, students frequently experience academic difficulties due to interconnected behavioral, socio-demographic, and "
        "support factors—including insufficient study time, frequent absenteeism, prior class failures, and family circumstances. "
        "In practice, educational institutions often detect struggling learners only after examination grades are published, when "
        "timely remediation is difficult. The main problem addressed by this project is predicting whether a student is at risk "
        "of failing (G3 &lt; 10) using non-grade characteristics without relying on previous period examination grades (G1 and G2).",
        styles["body"],
    ))

    story.append(Paragraph("1.2 Research Question", styles["h2"]))
    rq_tbl = Table(
        [[Paragraph(
            "Research Question: Can supervised machine learning predict whether a student is at risk of failing "
            "based on their study habits, attendance, family background, and other non-academic characteristics?",
            styles["rq_box"],
        )]],
        colWidths=[content_w],
    )
    rq_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EDF4FA")),
                ("LINEBEFORE", (0, 0), (0, -1), 3, accent),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(rq_tbl)
    story.append(Spacer(1, 3))

    story.append(Paragraph("1.3 Project Objectives", styles["h2"]))
    objectives = [
        "1. Identify non-grade demographic, behavioral, and school factors associated with final academic outcomes.",
        "2. Acquire, audit, and preprocess the publicly available UCI Student Performance dataset (student-por.csv).",
        "3. Conduct Exploratory Data Analysis (EDA) across study time, attendance, family support, and prior failures.",
        "4. Benchmark a Majority-Class Baseline against three leakage-free ML pipelines: Logistic Regression, Decision Tree, and Random Forest.",
        "5. Prioritize At-Risk Recall alongside Accuracy, Precision, and F1-score to minimize missed struggling students.",
        "6. Extract the most influential predictors and interpret their practical value for early academic intervention.",
    ]
    for obj in objectives:
        story.append(Paragraph(obj, styles["bullet"]))

    story.append(Paragraph("1.4 Originality and Importance", styles["h2"]))
    story.append(Paragraph(
        "<b>Originality:</b> Many published benchmarks on the UCI Student Performance dataset achieve high accuracy primarily by "
        "including first- and second-period grades (G1 and G2) as predictors. This study deliberately removes G1 and G2 to isolate "
        "how well non-grade student characteristics alone indicate academic risk. Furthermore, because only 15.41% of students fail, "
        "a naive majority-class baseline reaches 84.62% test accuracy while missing every failing student; therefore, this study "
        "applies class-weighted learning and prioritizes Recall for the minority At-Risk class.<br/>"
        "<b>Importance:</b> Identifying non-grade risk factors enables schools to target tutoring, mentoring, and attendance "
        "counseling more effectively, turning reactive grading into proactive academic support.",
        styles["body"],
    ))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 2: SECTION 2 (DATA ACQUISITION & PREPROCESSING)
    # =========================================================================
    story.append(Paragraph("2. Data Acquisition and Preprocessing", styles["h1"]))

    story.append(Paragraph("2.1 Dataset Source and Description", styles["h2"]))
    story.append(Paragraph(
        "The dataset is the official <b>Student Performance Dataset</b> from the UCI Machine Learning Repository (Cortez & Silva, 2008), "
        "collected via school reports and questionnaires across two Portuguese secondary schools (Gabriel Pereira and Mousinho da Silveira). "
        f"This project analyzes the Portuguese-language subset (<code>student-por.csv</code>), comprising <b>{m['dataset_rows']} student records</b> "
        f"and <b>{m['dataset_cols']} attributes</b> spanning demographics, family background, study habits, attendance, and social behavior.",
        styles["body"],
    ))

    attr_rows = [
        ["Demographic", "school, sex, age, address (urban/rural)", "4 attributes"],
        ["Family Background", "famsize, Pstatus, Medu, Fedu, Mjob, Fjob, guardian, famrel", "8 attributes"],
        ["Study & School", "reason, traveltime, studytime, failures, schoolsup, famsup, paid, higher", "8 attributes"],
        ["Attendance & Social", "activities, nursery, internet, romantic, freetime, goout, Dalc, Walc, health, absences", "10 attributes"],
        ["Academic Grades", "G1 (1st period), G2 (2nd period) [Excluded]; G3 (Final grade -> Target)", "3 attributes"],
    ]
    story.append(make_styled_table(["Category", "Attributes in Dataset", "Count"], attr_rows, [content_w * 0.22, content_w * 0.64, content_w * 0.14], styles, navy, center_cols=[2]))
    story.append(Spacer(1, 3))

    story.append(Paragraph("2.2 Target Definition and Leakage Prevention", styles["h2"]))
    story.append(Paragraph(
        f"The final examination grade <code>G3</code> (0–20 scale) is converted into a binary classification target named "
        f"<code>academic_status</code>: students scoring <b>below 10/20</b> are labeled <b>1 (At Risk of Failing: {m['at_risk_count']} students, "
        f"{m['at_risk_pct']}%)</b>, while students scoring <b>10 or above</b> are labeled <b>0 (Passing: {m['passing_count']} students, "
        f"{m['passing_pct']}%)</b>. Both <code>G1</code> and <code>G2</code> are excluded from the feature matrix <code>X</code>, "
        "leaving <b>30 non-grade input features</b> (13 numerical, 17 categorical).",
        styles["body"],
    ))

    story.append(Paragraph("2.3 Data Cleaning and Pipeline Preprocessing", styles["h2"]))
    clean_steps = [
        f"• <b>Integrity Audit:</b> Verified <b>{m['missing_values']} missing values</b> and <b>{m['duplicates']} duplicate rows</b>; confirmed valid numeric bounds across all 649 records.",
        "• <b>Stratified Partitioning:</b> Split data 80% training (519 records) / 20% testing (130 records) using stratification to preserve the 15.41% at-risk class ratio in both splits.",
        "• <b>Leakage-Free Transformation:</b> Built a scikit-learn <code>ColumnTransformer</code> inside each model <code>Pipeline</code> applying <code>StandardScaler</code> to the 13 numerical features and <code>OneHotEncoder(handle_unknown='ignore')</code> to the 17 categorical features—ensuring scaling parameters are fit strictly on training folds.",
    ]
    for s in clean_steps:
        story.append(Paragraph(s, styles["bullet"]))

    story.append(Spacer(1, 2))
    snippet_1 = """
# Load UCI dataset, define binary target, and exclude prior grades (G1, G2)
df = pd.read_csv("data/student-por.csv", sep=";")
df["academic_status"] = (df["G3"] < 10).astype(int)  # 1 = At Risk, 0 = Passing
X = df.drop(columns=["G1", "G2", "G3", "academic_status"])
y = df["academic_status"]

num_cols = X.select_dtypes(include=[np.number]).columns.tolist()   # 13 numeric features
cat_cols = X.select_dtypes(exclude=[np.number]).columns.tolist()   # 17 categorical features

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, stratify=y, random_state=42
)
preprocessor = ColumnTransformer([
    ("num", StandardScaler(), num_cols),
    ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
])
"""
    story.append(make_code_box(snippet_1, styles, content_w))
    story.append(Paragraph("Code Snippet 1: Target construction, grade-leakage removal, stratified 80/20 split, and ColumnTransformer setup.", styles["caption"]))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 3: SECTION 3 (EDA & AI TECHNIQUES)
    # =========================================================================
    story.append(Paragraph("3. Exploratory Data Analysis and AI Techniques", styles["h1"]))

    story.append(Paragraph("3.1 Exploratory Data Analysis (EDA) Findings", styles["h2"]))
    eda_points = [
        f"• <b>Performance Distribution:</b> {m['passing_count']} students ({m['passing_pct']}%) pass while {m['at_risk_count']} ({m['at_risk_pct']}%) are at risk, representing a 5.5:1 class imbalance.",
        f"• <b>Weekly Study Time:</b> Failure risk drops steadily with study hours: {m['studytime_at_risk_pct']['< 2 hrs']}% (&lt;2h), {m['studytime_at_risk_pct']['2–5 hrs']}% (2–5h), {m['studytime_at_risk_pct']['5–10 hrs']}% (5–10h), and {m['studytime_at_risk_pct']['> 10 hrs']}% (&gt;10h).",
        f"• <b>School Attendance:</b> At-risk students average {m['absences_stats']['at_risk_mean']} absences (median {m['absences_stats']['at_risk_median']}) vs. {m['absences_stats']['passing_mean']} (median {m['absences_stats']['passing_median']}) for passing students; risk rises notably at 10+ absences.",
        f"• <b>Family Support &amp; Prior Failures:</b> Students with family support fail slightly less often ({m['famsup_at_risk_pct']['yes']}% vs. {m['famsup_at_risk_pct']['no']}%). Prior class failures show a sharp risk escalation: {m['failures_at_risk_pct']['0']}% (0 failures), {m['failures_at_risk_pct']['1']}% (1), {m['failures_at_risk_pct']['2']}% (2), and {m['failures_at_risk_pct']['3']}% (3).",
    ]
    for p in eda_points:
        story.append(Paragraph(p, styles["bullet"]))

    # 2x2 EDA visual grid (Charts 1-4)
    img_w = (content_w - 6) / 2
    img_h_row1 = 44 * mm
    img_h_row2 = 46 * mm
    eda_grid = Table(
        [
            [
                Image(str(BASE_DIR / "figures/01_academic_performance_distribution.png"), width=img_w, height=img_h_row1, kind="proportional"),
                Image(str(BASE_DIR / "figures/02_study_time_analysis.png"), width=img_w, height=img_h_row1, kind="proportional"),
            ],
            [
                Paragraph("Fig 1: Academic status distribution (Passing vs. At Risk).", styles["caption"]),
                Paragraph("Fig 2: Weekly study time vs. outcome counts and at-risk rate.", styles["caption"]),
            ],
            [
                Image(str(BASE_DIR / "figures/03_attendance_analysis.png"), width=img_w, height=img_h_row2, kind="proportional"),
                Image(str(BASE_DIR / "figures/04_correlation_heatmap.png"), width=img_w, height=img_h_row2, kind="proportional"),
            ],
            [
                Paragraph("Fig 3: School absences comparison and absence-bracket risk.", styles["caption"]),
                Paragraph("Fig 4: Numerical correlation heatmap with academic_status.", styles["caption"]),
            ],
        ],
        colWidths=[img_w, img_w],
    )
    eda_grid.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 2),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                ("TOPPADDING", (0, 0), (-1, -1), 1),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )
    story.append(eda_grid)

    story.append(Paragraph("3.2 Supervised Machine Learning Techniques and Justification", styles["h2"]))
    story.append(Paragraph(
        "A <b>Majority Baseline</b> (<code>DummyClassifier(strategy='most_frequent')</code>) is benchmarked alongside three supervised "
        "classifiers trained inside uniform pipelines using <code>class_weight='balanced'</code> to counter the 84.6% / 15.4% imbalance "
        "(a majority baseline achieves 84.62% test accuracy with 0% at-risk recall): "
        "<b>(1) Logistic Regression</b> provides a linear probability baseline; "
        "<b>(2) Decision Tree</b> (<code>max_depth=5, min_samples_leaf=5</code>) learns interpretable rules; and "
        "<b>(3) Random Forest</b> (300 trees, <code>max_depth=5, min_samples_leaf=4</code>) reduces single-tree variance. "
        "Models are compared via 5-fold Stratified CV on training data and evaluated on the 20% test set using Accuracy, Precision, Recall, and F1-score.",
        styles["body"],
    ))

    snippet_2 = """
models = {
    "Majority Baseline": DummyClassifier(strategy="most_frequent"),
    "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42),
    "Decision Tree": DecisionTreeClassifier(max_depth=5, min_samples_leaf=5, class_weight="balanced", random_state=42),
    "Random Forest": RandomForestClassifier(n_estimators=300, max_depth=5, min_samples_leaf=4, class_weight="balanced", random_state=42),
}
for name, clf in models.items():
    pipe = Pipeline([("preprocessor", preprocessor), ("classifier", clf)])
    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)  # Evaluated on Accuracy, Precision, Recall(At-Risk), F1
"""
    story.append(make_code_box(snippet_2, styles, content_w))
    story.append(Paragraph("Code Snippet 2: Class-weighted model definitions and leakage-free training/evaluation pipeline.", styles["caption"]))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 4: SECTION 4 (EXPERIMENTAL RESULTS & INTERPRETATION)
    # =========================================================================
    story.append(Paragraph("4. Experimental Results and Interpretation", styles["h1"]))

    story.append(Paragraph("4.1 Quantitative Model Performance Comparison", styles["h2"]))
    perf_rows = []
    for model_name in ["Majority Baseline", "Logistic Regression", "Decision Tree", "Random Forest"]:
        tr = m["test_results"][model_name]
        cv = m["cv_results"][model_name]
        is_best = model_name == m["best_model"]
        display_name = f"<b>{model_name} (Best)</b>" if is_best else model_name
        perf_rows.append([
            display_name,
            f"{cv['CV Accuracy']:.4f}",
            f"{cv['CV Recall']:.4f}",
            f"{tr['Accuracy']:.4f}",
            f"{tr['Precision']:.4f}",
            f"{tr['Recall']:.4f}",
            f"{tr['F1-score']:.4f}",
        ])
    story.append(
        make_styled_table(
            ["Model", "5-Fold CV Acc", "5-Fold CV Recall", "Test Accuracy", "Test Precision", "Test Recall (At-Risk)", "Test F1-score"],
            perf_rows,
            [content_w * 0.25, content_w * 0.12, content_w * 0.13, content_w * 0.12, content_w * 0.12, content_w * 0.14, content_w * 0.12],
            styles,
            navy,
            center_cols=[1, 2, 3, 4, 5, 6],
        )
    )
    story.append(Spacer(1, 3))

    # Charts 5, 6, 7 layout: Model comparison wide on top, Confusion Matrix + Feature Importance below
    story.append(Image(str(BASE_DIR / "figures/05_model_comparison.png"), width=content_w * 0.86, height=44 * mm, kind="proportional"))
    story.append(Paragraph("Fig 5: Held-out test set performance vs. Majority Baseline (At-Risk positive class).", styles["caption"]))

    cm_w = content_w * 0.42
    fi_w = content_w * 0.56
    bottom_charts = Table(
        [
            [
                Image(str(BASE_DIR / "figures/06_confusion_matrix.png"), width=cm_w, height=45 * mm, kind="proportional"),
                Image(str(BASE_DIR / "figures/07_feature_importance.png"), width=fi_w, height=45 * mm, kind="proportional"),
            ],
            [
                Paragraph(
                    f"Fig 6: Random Forest confusion matrix (TP={m['best_confusion_matrix']['tp']}, "
                    f"FN={m['best_confusion_matrix']['fn']}, FP={m['best_confusion_matrix']['fp']}, TN={m['best_confusion_matrix']['tn']}).",
                    styles["caption"],
                ),
                Paragraph("Fig 7: Top 15 influential variables (Random Forest grouped Gini importance).", styles["caption"]),
            ],
        ],
        colWidths=[content_w * 0.43, content_w * 0.57],
    )
    bottom_charts.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 2),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                ("TOPPADDING", (0, 0), (-1, -1), 1),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )
    story.append(bottom_charts)

    story.append(Paragraph("4.2 Direct Answers to Research Interpretation Questions", styles["h2"]))
    mb = m["test_results"]["Majority Baseline"]
    rf = m["test_results"]["Random Forest"]
    lr = m["test_results"]["Logistic Regression"]
    dt = m["test_results"]["Decision Tree"]
    cm_vals = m["best_confusion_matrix"]
    top_feats = ", ".join(f"{x['feature']} ({x['importance']:.3f})" for x in m["top_features"][:5])

    qa_items = [
        f"<b>1. At-risk proportion:</b> {m['at_risk_count']} of {m['dataset_rows']} students ({m['at_risk_pct']}%) scored G3 &lt; 10 and are at risk of failing.",
        f"<b>2. Weekly study time:</b> Higher study time strongly lowers risk—from {m['studytime_at_risk_pct']['< 2 hrs']}% (&lt;2h/wk) to {m['studytime_at_risk_pct']['> 10 hrs']}% (&gt;10h/wk), with negative correlation r = {m['top_correlations']['studytime']}.",
        f"<b>3. School absenteeism:</b> At-risk students record higher mean absences ({m['absences_stats']['at_risk_mean']} vs. {m['absences_stats']['passing_mean']}), confirming attendance is a visible behavioral warning signal.",
        f"<b>4. Influential characteristics:</b> Grouping one-hot categories by original variable highlights {top_feats}, plus <code>reason</code> (0.035), <code>famrel</code> (0.032), and <code>absences</code> (0.028). Prior <code>failures</code> also has the highest linear correlation (r = {m['top_correlations']['failures']}).",
        f"<b>5. Best algorithm vs. baseline:</b> Although the Majority Baseline reaches {mb['Accuracy']:.2%} test accuracy, it catches <b>0/20</b> at-risk students (Recall {mb['Recall']:.2f}, F1 {mb['F1-score']:.2f}). <b>Random Forest</b> outperforms Logistic Regression (Recall {lr['Recall']:.2f}, F1 {lr['F1-score']:.2f}) and Decision Tree (Recall {dt['Recall']:.2f}, F1 {dt['F1-score']:.2f}), achieving Accuracy {rf['Accuracy']:.4f}, Precision {rf['Precision']:.4f}, Recall {rf['Recall']:.4f}, and F1 {rf['F1-score']:.4f} (detecting <b>{cm_vals['tp']}/20</b> at-risk students without G1/G2).",
    ]
    for item in qa_items:
        story.append(Paragraph(item, styles["bullet"]))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 5: SECTION 5 (DISCUSSION, CONCLUSION, REFLECTION & REFERENCES)
    # =========================================================================
    story.append(Paragraph("5. Discussion, Reflection, Conclusion, and References", styles["h1"]))

    story.append(Paragraph("5.1 Discussion and Practical Implications", styles["h2"]))
    story.append(Paragraph(
        "The experimental results demonstrate that non-grade enrollment and behavioral attributes—without previous period grades "
        "(G1 and G2)—carry real predictive value. Crucially, while a naive Majority Baseline reaches <b>84.62% test accuracy</b> "
        "(84.59% overall), it achieves <b>0% recall</b> and fails to identify any of the 20 at-risk students. Random Forest sacrifices "
        "just over two percentage points of raw accuracy (82.31%) to achieve <b>75.00% at-risk recall (15/20 caught)</b> and 0.5660 "
        "F1-score, and stabilizes predictions compared to a single Decision Tree (whose F1 drops from 0.4566 CV to 0.3667 test). "
        "Although Random Forest raises 18 false positives among 110 passing students (Precision = 0.4545), in educational advising "
        "a false alarm prompts a low-cost check-in whereas a false negative leaves a struggling student unidentified.",
        styles["body"],
    ))

    story.append(Paragraph("5.2 Reflection", styles["h2"]))
    story.append(Paragraph("<b>Challenges Faced</b>", styles["body"]))
    challenges = [
        "• <b>Accuracy Paradox &amp; Class Imbalance:</b> Predicting every student as Passing achieves 84.62% test accuracy (0% at-risk recall). Resolving this required benchmarking a Majority Baseline and applying <code>class_weight='balanced'</code> across all models.",
        "• <b>Avoiding Data Leakage:</b> Ensuring scaling, encoding, and cross-validation all occurred strictly inside scikit-learn <code>Pipeline</code> objects—and verifying <code>G1</code>/<code>G2</code> exclusion—required disciplined workflow design.",
        "• <b>Feature Interpretability &amp; Overfitting:</b> With 519 training rows and one-hot expansion, unconstrained trees overfit; tuning <code>max_depth</code>/<code>min_samples_leaf</code> and grouping one-hot importances by original variable improved stability and clarity.",
    ]
    for c in challenges:
        story.append(Paragraph(c, styles["bullet"]))

    story.append(Paragraph("<b>Knowledge Gained</b>", styles["body"]))
    learned = [
        "• End-to-end execution of a reproducible data science pipeline: data auditing, hypothesis-driven EDA, preprocessing pipelines, stratified validation, and publication-grade visualization.",
        "• Understanding why evaluation metrics must reflect domain costs—prioritizing Recall and F1-score against a Majority Baseline rather than headline accuracy.",
        "• Grouping encoded feature importances back to original attributes alongside bivariate correlations to extract clear educational insights.",
    ]
    for l in learned:
        story.append(Paragraph(l, styles["bullet"]))

    story.append(Paragraph("<b>Project Limitations</b>", styles["body"]))
    limitations = [
        "• <b>Scope &amp; Measurement Timing:</b> Records come from only two Portuguese secondary schools (n = 649), and the dataset summarizes attributes across the academic period without establishing pre-exam collection timing.",
        "• <b>Correlation vs. Causation:</b> Observational associations (e.g., higher failure rates with prior failures or alcohol consumption) do not establish causal mechanisms.",
        "• <b>Advisory Role Only:</b> Predictive scores (Recall 75%, Precision 45.5%) must inform supportive educator interventions rather than automated punitive decisions.",
    ]
    for lim in limitations:
        story.append(Paragraph(lim, styles["bullet"]))

    story.append(Paragraph("5.3 Conclusion", styles["h2"]))
    story.append(Paragraph(
        "This project showed that non-grade student attributes—led by school context, prior class failures, higher-education aspirations, "
        "weekly study time, parental education, and absences—provide meaningful signal for identifying at-risk students without using G1 "
        "or G2 grades. Using class-balanced pipelines on the UCI Portuguese dataset, Random Forest achieved 82.31% accuracy, 0.7500 at-risk "
        "Recall, and 0.5660 F1-score, outperforming both Logistic Regression, Decision Tree, and the 0%-recall Majority Baseline.",
        styles["body"],
    ))

    story.append(Paragraph("5.4 References", styles["h2"]))
    refs = [
        "Cortez, P., &amp; Silva, A. M. G. (2008). Using data mining to predict secondary school student performance. In A. Brito &amp; J. Teixeira (Eds.), <i>Proceedings of 5th Future Business Technology Conference (FUBUTEC 2008)</i> (pp. 5–12). EUROSIS.",
        "Cortez, P. (2014). <i>Student Performance Dataset</i> [Data set]. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/320/student+performance",
        "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., et al. (2011). Scikit-learn: Machine learning in Python. <i>Journal of Machine Learning Research</i>, 12, 2825–2830.",
        "Breiman, L. (2001). Random forests. <i>Machine Learning</i>, 45(1), 5–32.",
    ]
    for r in refs:
        story.append(Paragraph(r, styles["ref"]))

    doc.build(story, onFirstPage=draw_header_footer, onLaterPages=draw_header_footer)

    reader = PdfReader(out_path)
    num_pages = len(reader.pages)
    print(f"Generated {out_path} with {num_pages} page(s).")
    if num_pages > 5:
        raise RuntimeError(f"Report exceeded 5-page limit ({num_pages} pages)!")


if __name__ == "__main__":
    generate_pdf()
