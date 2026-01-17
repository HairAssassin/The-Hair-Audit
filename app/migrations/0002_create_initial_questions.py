from django.db import migrations

def create_questions(apps, schema_editor):
    # We use apps.get_model to refer to the models as they exist at this point in history
    Question = apps.get_model("app", "Question")
    Choice = apps.get_model("app", "Choice")

    # 1. Hair Texture (Single Choice)
    q1 = Question.objects.create(
        text="Which best describes your natural hair texture?",
        help_text="Select the one that matches the majority of your hair.",
        question_type="single",
        order=1,
        is_active=True
    )
    Choice.objects.create(question=q1, label="Straight (Type 1)", value="straight", order=1)
    Choice.objects.create(question=q1, label="Wavy (Type 2)", value="wavy", order=2)
    Choice.objects.create(question=q1, label="Curly (Type 3)", value="curly", order=3)
    Choice.objects.create(question=q1, label="Coily/Kinky (Type 4)", value="coily", order=4)

    # 2. Strand Thickness (Single Choice)
    q2 = Question.objects.create(
        text="How would you describe your individual hair strands?",
        help_text="Take a single strand and roll it between your fingers.",
        question_type="single",
        order=2,
        is_active=True
    )
    Choice.objects.create(question=q2, label="Fine (Hard to feel)", value="fine", order=1)
    Choice.objects.create(question=q2, label="Medium (Feels like cotton thread)", value="medium", order=2)
    Choice.objects.create(question=q2, label="Coarse (Feels wiry/distinct)", value="coarse", order=3)

    # 3. Scalp Condition (Multi Choice)
    q3 = Question.objects.create(
        text="How does your scalp typically feel?",
        help_text="Select all that apply.",
        question_type="multi",
        order=3,
        is_active=True
    )
    Choice.objects.create(question=q3, label="Oily", value="oily", order=1)
    Choice.objects.create(question=q3, label="Dry", value="dry", order=2)
    Choice.objects.create(question=q3, label="Itchy or Flaky", value="itchy_flaky", order=3)
    Choice.objects.create(question=q3, label="Sensitive", value="sensitive", order=4)
    Choice.objects.create(question=q3, label="Normal/Balanced", value="normal", order=5)

    # 4. Chemical History (Multi Choice)
    q4 = Question.objects.create(
        text="Have you had any chemical services in the last 2 years?",
        help_text="Select all that apply.",
        question_type="multi",
        order=4,
        is_active=True
    )
    Choice.objects.create(question=q4, label="Bleach / Highlights", value="bleach", order=1)
    Choice.objects.create(question=q4, label="Permanent Color", value="color", order=2)
    Choice.objects.create(question=q4, label="Relaxer / Texturizer", value="relaxer", order=3)
    Choice.objects.create(question=q4, label="Keratin / Smoothing Treatment", value="keratin", order=4)
    Choice.objects.create(question=q4, label="None / Virgin Hair", value="none", order=5)

    # 5. Wash Frequency (Single Choice)
    q5 = Question.objects.create(
        text="How often do you wash your hair?",
        help_text="Be honest!",
        question_type="single",
        order=5,
        is_active=True
    )
    Choice.objects.create(question=q5, label="Daily", value="daily", order=1)
    Choice.objects.create(question=q5, label="Every 2-3 days", value="2_3_days", order=2)
    Choice.objects.create(question=q5, label="Weekly", value="weekly", order=3)
    Choice.objects.create(question=q5, label="Bi-weekly or less", value="biweekly", order=4)

    # 6. Heat Styling (Single Choice)
    q6 = Question.objects.create(
        text="How often do you use heat styling tools (blow dryer, flat iron, curling iron)?",
        help_text="Be honest, heat damage is real!",
        question_type="single",
        order=6,
        is_active=True
    )
    Choice.objects.create(question=q6, label="Daily", value="daily", order=1)
    Choice.objects.create(question=q6, label="Weekly", value="weekly", order=2)
    Choice.objects.create(question=q6, label="A few times a month", value="monthly", order=3)
    Choice.objects.create(question=q6, label="Rarely or Never", value="rarely", order=4)

    # 7. Porosity (Single Choice)
    q7 = Question.objects.create(
        text="When you wet your hair, how long does it take to get fully saturated?",
        help_text="This helps us understand your porosity.",
        question_type="single",
        order=7,
        is_active=True
    )
    Choice.objects.create(question=q7, label="Immediately (High Porosity)", value="high", order=1)
    Choice.objects.create(question=q7, label="A few minutes (Medium Porosity)", value="medium", order=2)
    Choice.objects.create(question=q7, label="Water beads up/Takes forever (Low Porosity)", value="low", order=3)

    # 8. Density (Single Choice)
    q8 = Question.objects.create(
        text="When your hair is dry and loose, how much of your scalp can you see?",
        help_text="Look in the mirror without parting your hair specifically.",
        question_type="single",
        order=8,
        is_active=True
    )
    Choice.objects.create(question=q8, label="A lot (Low Density)", value="low", order=1)
    Choice.objects.create(question=q8, label="Some (Medium Density)", value="medium", order=2)
    Choice.objects.create(question=q8, label="None / Very little (High Density)", value="high", order=3)

    # 9. Current Products (Text)
    q9 = Question.objects.create(
        text="What brands or products are you currently using?",
        help_text="List shampoos, conditioners, and stylers.",
        question_type="text",
        order=9,
        is_active=True
    )

    # 10. Specific Goals (Text)
    q10 = Question.objects.create(
        text="Is there anything specific you want your stylist to know?",
        help_text="e.g., struggling with breakage at the nape, want more volume...",
        question_type="text",
        order=10,
        is_active=True
    )

def remove_questions(apps, schema_editor):
    Question = apps.get_model("app", "Question")
    Question.objects.all().delete()

class Migration(migrations.Migration):

    dependencies = [
        ("app", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_questions, remove_questions),
    ]