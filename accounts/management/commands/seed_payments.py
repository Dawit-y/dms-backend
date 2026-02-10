from django.core.management.base import BaseCommand
from faker import Faker
import random
from decimal import Decimal
from accounts.models import Project, ProjectPayment


class Command(BaseCommand):
    help = "Seed the ProjectPayment table with fake data"

    def add_arguments(self, parser):
        parser.add_argument(
            "--count", type=int, default=50, help="Number of payments to create"
        )

    def handle(self, *args, **options):
        fake = Faker()
        count = options["count"]

        # Get all project IDs to link payments to existing projects
        project_ids = list(Project.objects.values_list("id", flat=True))

        if not project_ids:
            self.stdout.write(
                self.style.ERROR("No projects found. Seed projects first!")
            )
            return

        # Extract choice values from the model
        methods = [choice[0] for choice in ProjectPayment.PaymentMethod.choices]
        statuses = [choice[0] for choice in ProjectPayment.PaymentStatus.choices]

        self.stdout.write(self.style.NOTICE(f"Seeding {count} fake payments..."))

        for _ in range(count):
            ProjectPayment.objects.create(
                project_id=random.choice(project_ids),
                amount=Decimal(str(round(random.uniform(100, 5000), 2))),
                payment_date=fake.date_between(start_date="-1y", end_date="today"),
                payment_method=random.choice(methods),
                status=random.choice(statuses),
                receipt_number=f"REC-{fake.unique.bothify(text='??###-####')}".upper(),
                description=fake.sentence(nb_words=6),
            )

        self.stdout.write(self.style.SUCCESS(f"Successfully seeded {count} payments!"))
