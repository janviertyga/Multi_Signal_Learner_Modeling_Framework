"""
Seeds a runnable demo: one school (Section 3.3's rural pilot site
analogue), the five Table-of-Specifications skills (Table 3.3), a spread
of modules per skill/difficulty, a formative assessment/question bank, and
demo accounts (admin / teacher / two students).

Usage:
    python manage.py seed_demo
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import School
from content.models import Assessment, Module, Question, Skill

User = get_user_model()

SKILLS = [
    ("computing_concepts", "Computing Concepts & Digital Literacy", 20.0),
    ("programming_fundamentals", "Programming Fundamentals & Algorithms", 27.5),
    ("databases", "Databases & Data Management", 20.0),
    ("networks", "Networks & Connectivity", 17.5),
    ("digital_safety", "Digital Safety, Ethics & Society", 15.0),
]

BLOOM_BY_DIFFICULTY = {
    1: Module.BloomLevel.KNOWLEDGE,
    2: Module.BloomLevel.KNOWLEDGE,
    3: Module.BloomLevel.COMPREHENSION,
    4: Module.BloomLevel.APPLICATION,
    5: Module.BloomLevel.ANALYSIS,
}


class Command(BaseCommand):
    help = "Seed demo data for the MELF prototype (school, skills, modules, questions, demo accounts)."

    @transaction.atomic
    def handle(self, *args, **options):
        school = self._seed_school()
        skills = self._seed_skills()
        self._seed_modules(skills)
        self._seed_assessment_bank(skills)
        users = self._seed_users(school)

        self.stdout.write(self.style.SUCCESS("Seed complete."))
        self.stdout.write("Demo accounts (all password: DemoPass123!):")
        for u in users:
            self.stdout.write(f"  - {u.username} [{u.role}]")

    def _seed_school(self):
        school, _ = School.objects.get_or_create(
            name="Nyagatare Rural Secondary School",
            defaults=dict(site_type="rural", district="Nyagatare", low_bandwidth_mode=True),
        )
        return school

    def _seed_skills(self):
        skills = {}
        for code, name, weight in SKILLS:
            skill, _ = Skill.objects.get_or_create(code=code, defaults=dict(name=name, weight_percent=weight))
            skills[code] = skill
        return skills

    def _seed_modules(self, skills):
        titles = {
            "computing_concepts": "Digital Literacy Basics",
            "programming_fundamentals": "Programming Fundamentals",
            "databases": "Databases & Data Management",
            "networks": "Networks & Connectivity",
            "digital_safety": "Digital Safety & Ethics",
        }
        for code, skill in skills.items():
            for difficulty in range(1, 6):
                Module.objects.get_or_create(
                    title=f"{titles[code]} — Level {difficulty}",
                    skill=skill,
                    difficulty=difficulty,
                    defaults=dict(
                        bloom_level=BLOOM_BY_DIFFICULTY[difficulty],
                        summary=f"{titles[code]} content targeted at difficulty band {difficulty}/5.",
                        estimated_minutes=10 + difficulty * 2,
                        payload_kb=150 + difficulty * 50,
                    ),
                )

    def _seed_assessment_bank(self, skills):
        assessment, _ = Assessment.objects.get_or_create(
            title="ICT Formative Check — Unit 1", assessment_type=Assessment.AssessmentType.FORMATIVE
        )
        bank = [
            ("computing_concepts", "knowledge", "Which device is an example of an input device?", ["Keyboard", "Monitor", "Printer", "Speaker"], "Keyboard", 1),
            ("computing_concepts", "comprehension", "What is the main purpose of an operating system?", ["Manage hardware and software resources", "Browse the internet", "Edit photos", "Send email"], "Manage hardware and software resources", 2),
            ("programming_fundamentals", "knowledge", "In Python, which symbol starts a comment?", ["#", "//", "<!--", "'''only'''"], "#", 1),
            ("programming_fundamentals", "comprehension", "What does a 'for' loop do?", ["Repeats a block of code a set number of times", "Declares a variable", "Ends a program", "Imports a library"], "Repeats a block of code a set number of times", 2),
            ("programming_fundamentals", "application", "What will 'print(2 + 3 * 2)' output?", ["8", "10", "7", "12"], "8", 3),
            ("programming_fundamentals", "analysis", "Which change makes a bubble-sort algorithm more efficient on a nearly-sorted list?", ["Adding an early-exit flag when no swaps occur", "Removing the inner loop", "Sorting in reverse first", "Doubling the array size"], "Adding an early-exit flag when no swaps occur", 4),
            ("databases", "knowledge", "In a relational database, a table row is also called a:", ["Record", "Column", "Query", "Schema"], "Record", 1),
            ("databases", "comprehension", "What is a primary key used for?", ["Uniquely identifying a record in a table", "Formatting text", "Compressing data", "Connecting to the internet"], "Uniquely identifying a record in a table", 2),
            ("networks", "knowledge", "What does 'Wi-Fi' primarily provide?", ["Wireless network connectivity", "Data storage", "Video editing", "Word processing"], "Wireless network connectivity", 1),
            ("networks", "comprehension", "What is the role of an IP address?", ["Uniquely identifying a device on a network", "Storing files", "Rendering web pages", "Encrypting passwords"], "Uniquely identifying a device on a network", 2),
            ("digital_safety", "knowledge", "A strong password should include:", ["A mix of letters, numbers, and symbols", "Only your name", "Only numbers", "The word 'password'"], "A mix of letters, numbers, and symbols", 1),
            ("digital_safety", "comprehension", "Why should you avoid sharing your password with friends?", ["It protects your account from unauthorized access", "It slows down the internet", "It uses more data", "It is required by law"], "It protects your account from unauthorized access", 2),
        ]
        for order, (skill_code, bloom, text, choices, correct, difficulty) in enumerate(bank, start=1):
            Question.objects.get_or_create(
                assessment=assessment,
                skill=skills[skill_code],
                order=order,
                defaults=dict(
                    bloom_level=bloom,
                    question_type=Question.QuestionType.MULTIPLE_CHOICE,
                    text=text,
                    choices=choices,
                    correct_answer=correct,
                    difficulty=difficulty,
                ),
            )

    def _seed_users(self, school):
        users = []

        admin, created = User.objects.get_or_create(
            username="admin_demo", defaults=dict(role="admin", school=school, is_staff=True, is_superuser=True)
        )
        if created:
            admin.set_password("DemoPass123!")
            admin.save()
        users.append(admin)

        teacher, created = User.objects.get_or_create(
            username="teacher_demo", defaults=dict(role="teacher", school=school, first_name="Alice")
        )
        if created:
            teacher.set_password("DemoPass123!")
            teacher.save()
        users.append(teacher)

        for i in (1, 2):
            student, created = User.objects.get_or_create(
                username=f"student_demo{i}",
                defaults=dict(role="student", school=school, first_name=f"Student{i}", anonymised_code=f"RW-STU-{i:04d}"),
            )
            if created:
                student.set_password("DemoPass123!")
                student.save()
            users.append(student)

        return users
