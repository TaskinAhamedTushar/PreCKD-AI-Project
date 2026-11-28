
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


def create_assessment_pdf(assessment):
    """
    Create a PDF assessment report.

    Returns:
        bytes: Generated PDF content.

    Research prototype only.
    """

    if not isinstance(assessment, dict):
        raise TypeError("Assessment must be a dictionary.")

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="Pre-CKD Research Prototype Assessment Report",
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=17,
        leading=22,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#176B5B"),
        spaceAfter=8,
    )

    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=18,
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#176B5B"),
        spaceBefore=12,
        spaceAfter=7,
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        fontSize=8.5,
        leading=12,
        spaceAfter=4,
    )

    small_style = ParagraphStyle(
        "SmallText",
        parent=styles["BodyText"],
        fontSize=7.5,
        leading=10,
    )

    story = []

    # -------------------------------------------------
    # SAFE FORMATTING HELPERS
    # -------------------------------------------------

    def safe_text(value):
        if value is None:
            return "Not available"

        if isinstance(value, float):
            return f"{value:.2f}"

        if isinstance(value, (dict, list, tuple)):
            return escape(str(value))

        return escape(str(value))

    def format_percent(value):
        """
        Format probability or threshold as percentage.

        Examples:
            0.068 -> 6.80%
            0.17  -> 17.00%
            6.8   -> 6.80%
        """

        if value is None:
            return "Not available"

        try:
            number = float(value)

            if not 0 <= number <= 100:
                return safe_text(value)

            if number <= 1:
                number *= 100

            return f"{number:.2f}%"

        except (TypeError, ValueError):
            return safe_text(value)

    def add_section(title):
        story.append(
            Paragraph(
                escape(str(title)),
                heading_style
            )
        )

    def add_table(rows, widths=None):
        formatted_rows = []

        for row in rows:
            formatted_rows.append([
                Paragraph(
                    safe_text(cell),
                    small_style
                )
                for cell in row
            ])

        table = Table(
            formatted_rows,
            colWidths=widths,
            repeatRows=1,
            hAlign="LEFT",
        )

        table.setStyle(TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#E5F3EF")
            ),
            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.HexColor("#176B5B")
            ),
            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.35,
                colors.HexColor("#D8E2E0")
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "TOP"
            ),
            (
                "LEFTPADDING",
                (0, 0),
                (-1, -1),
                7
            ),
            (
                "RIGHTPADDING",
                (0, 0),
                (-1, -1),
                7
            ),
            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                6
            ),
            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                6
            ),
        ]))

        story.append(table)
        story.append(Spacer(1, 5))

    def add_text(value):
        if value is not None:
            story.append(
                Paragraph(
                    safe_text(value),
                    body_style
                )
            )

    def add_mapping_section(title, data):
        if not isinstance(data, dict) or not data:
            return

        add_section(title)

        rows = [
            ["Item", "Value"]
        ]

        for key, value in data.items():
            rows.append([
                str(key).replace("_", " ").title(),
                value,
            ])

        add_table(
            rows,
            widths=[65 * mm, 105 * mm]
        )

    # -------------------------------------------------
    # ASSESSMENT DATA
    # -------------------------------------------------

    prediction = assessment.get("prediction", {})
    diet = assessment.get("diet", {})
    clinical = assessment.get("clinical", {})
    patient_data = assessment.get("patient_data", {})

    if not isinstance(prediction, dict):
        prediction = {}

    if not isinstance(diet, dict):
        diet = {}

    if not isinstance(clinical, dict):
        clinical = {}

    if not isinstance(patient_data, dict):
        patient_data = {}

    profile = diet.get("patient_profile", {})

    if not isinstance(profile, dict):
        profile = {}

    # -------------------------------------------------
    # REPORT HEADER
    # -------------------------------------------------

    story.append(
        Paragraph(
            "Pre-CKD Research Prototype",
            title_style
        )
    )

    story.append(
        Paragraph(
            "Patient Assessment and Dietary Recommendation Report",
            subtitle_style
        )
    )

    story.append(
        Paragraph(
            "<b>Research prototype only.</b> This report does not "
            "diagnose CKD and does not replace professional medical advice.",
            body_style
        )
    )

    story.append(Spacer(1, 8))

    # -------------------------------------------------
    # 1. PATIENT INFORMATION
    # -------------------------------------------------

    add_section("1. Patient Information")

    patient_name = assessment.get(
        "patient_name",
        "Not available"
    )

    patient_rows = [
        ["Field", "Value"],
        ["Patient name", patient_name],
        [
            "Age (years)",
            patient_data.get(
                "age",
                profile.get("age", "Not available")
            )
        ],
        [
            "Gender",
            patient_data.get(
                "gender",
                profile.get("gender", "Not available")
            )
        ],
        [
            "Weight (kg)",
            patient_data.get(
                "weight",
                profile.get("weight_kg", "Not available")
            )
        ],
        [
            "Height (cm)",
            patient_data.get(
                "height",
                profile.get("height_cm", "Not available")
            )
        ],
        [
            "BMI",
            assessment.get("bmi", "Not available")
        ],
    ]

    add_table(
        patient_rows,
        widths=[65 * mm, 105 * mm]
    )

    # -------------------------------------------------
    # 2. AI ALBUMINURIA SCREENING
    # -------------------------------------------------

    add_section("2. AI Albuminuria Screening")

    probability = prediction.get(
        "probability_percent",
        prediction.get("probability")
    )

    threshold = prediction.get("threshold")

    screening_rows = [
        ["Measure", "Result"],
        [
            "Model",
            prediction.get(
                "model_name",
                "Not available"
            )
        ],
        [
            "Model-generated score",
            format_percent(probability)
        ],
        [
            "Decision threshold",
            format_percent(threshold)
        ],
        [
            "Screening output",
            prediction.get(
                "result",
                "Not available"
            )
        ],
    ]

    add_table(
        screening_rows,
        widths=[65 * mm, 105 * mm]
    )

    add_text(
        "The model-generated score is not a calibrated clinical risk "
        "estimate. The screening output is not a CKD diagnosis."
    )

    # -------------------------------------------------
    # 3. CLINICAL MARKERS
    # -------------------------------------------------

    add_mapping_section(
        "3. Clinical Marker Assessment",
        clinical
    )

    # -------------------------------------------------
    # 4. NUTRITIONAL ASSESSMENT
    # -------------------------------------------------

    nutritional = diet.get(
        "nutritional_assessment",
        {}
    )

    add_mapping_section(
        "4. Nutritional Assessment",
        nutritional
    )

    # -------------------------------------------------
    # 5. ILLUSTRATIVE MEAL PLAN
    # -------------------------------------------------

    meal_plan = diet.get(
        "quantified_meal_plan",
        {}
    )

    if isinstance(meal_plan, dict) and meal_plan:

        add_section(
            "5. Illustrative Daily Meal Plan"
        )

        meal_rows = [
            ["Meal", "Food", "Quantity"]
        ]

        for meal_name, foods in meal_plan.items():

            if isinstance(foods, dict):

                for food_name, quantity in foods.items():

                    meal_rows.append([
                        str(meal_name).replace(
                            "_", " "
                        ).title(),
                        food_name,
                        quantity,
                    ])

            elif isinstance(foods, (list, tuple)):

                for food in foods:

                    meal_rows.append([
                        str(meal_name).replace(
                            "_", " "
                        ).title(),
                        food,
                        "As listed",
                    ])

            else:
                meal_rows.append([
                    str(meal_name).replace(
                        "_", " "
                    ).title(),
                    foods,
                    "As listed",
                ])

        add_table(
            meal_rows,
            widths=[
                45 * mm,
                85 * mm,
                40 * mm
            ]
        )

        add_text(
            "This meal plan is illustrative and has not been clinically "
            "validated or established as an individualized medical diet."
        )

    # -------------------------------------------------
    # 6. DAILY NUTRIENT TOTALS
    # -------------------------------------------------

    nutrient_totals = diet.get(
        "daily_nutrient_totals",
        {}
    )

    add_mapping_section(
        "6. Estimated Daily Nutrient Totals",
        nutrient_totals
    )

    add_text(
        "Food nutrient values are candidate database estimates. "
        "They require verification against authoritative food "
        "composition references and actual preparation methods."
    )

    # -------------------------------------------------
    # 7. NUTRITIONAL VALIDATION
    # -------------------------------------------------

    validation = diet.get(
        "nutritional_validation",
        {}
    )

    add_mapping_section(
        "7. Nutritional Plan Validation",
        validation
    )

    # -------------------------------------------------
    # 8. FOOD GUIDANCE
    # -------------------------------------------------

    guidance = diet.get(
        "food_guidance",
        {}
    )

    if isinstance(guidance, dict) and guidance:

        add_section(
            "8. General Food Guidance"
        )

        for key, value in guidance.items():

            story.append(
                Paragraph(
                    f"<b>{safe_text(str(key).replace('_', ' ').title())}:</b> "
                    f"{safe_text(value)}",
                    body_style
                )
            )

    # -------------------------------------------------
    # 9. MEDICAL SAFETY AND LIMITATIONS
    # -------------------------------------------------

    safety = diet.get(
        "medical_safety",
        {}
    )

    add_section(
        "9. Medical Safety and Limitations"
    )

    if isinstance(safety, dict):

        for key, value in safety.items():

            story.append(
                Paragraph(
                    f"<b>{safe_text(str(key).replace('_', ' ').title())}:</b> "
                    f"{safe_text(value)}",
                    body_style
                )
            )

    elif safety:

        add_text(safety)

    add_text(
        "A single urine albumin-to-creatinine ratio measurement cannot "
        "establish chronic kidney disease. CKD assessment requires "
        "clinical evaluation and evidence of kidney abnormalities "
        "persisting for at least three months."
    )

    add_text(
        "This application is a research prototype. It is not intended "
        "for diagnosis, treatment decisions, or replacement of a "
        "qualified healthcare professional."
    )

    # -------------------------------------------------
    # FOOTER
    # -------------------------------------------------

    def add_footer(canvas, document):

        canvas.saveState()

        canvas.setStrokeColor(
            colors.HexColor("#D8E2E0")
        )

        canvas.line(
            18 * mm,
            14 * mm,
            A4[0] - 18 * mm,
            14 * mm
        )

        canvas.setFont(
            "Helvetica",
            7
        )

        canvas.setFillColor(
            colors.HexColor("#64748B")
        )

        canvas.drawString(
            18 * mm,
            9 * mm,
            "Pre-CKD AI Research Prototype"
        )

        canvas.drawRightString(
            A4[0] - 18 * mm,
            9 * mm,
            f"Page {document.page}"
        )

        canvas.restoreState()

    # -------------------------------------------------
    # BUILD PDF
    # -------------------------------------------------

    doc.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    pdf_bytes = buffer.getvalue()

    buffer.close()

    return pdf_bytes
