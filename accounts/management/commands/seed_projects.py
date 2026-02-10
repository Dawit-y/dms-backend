from django.core.management.base import BaseCommand
from faker import Faker
from accounts.models import Project
import random
from decimal import Decimal


class Command(BaseCommand):
    help = "Seed the Project table with fake data"

    def add_arguments(self, parser):
        parser.add_argument(
            "--count", type=int, default=10, help="Number of projects to create"
        )

    def handle(self, *args, **options):
        fake = Faker()
        count = options["count"]
        statuses = [choice[0] for choice in Project.Status.choices]

        self.stdout.write(self.style.NOTICE(f"Seeding {count} fake projects..."))

        for _ in range(count):
            Project.objects.create(
                title=fake.sentence(nb_words=4),
                budget=Decimal(str(round(random.uniform(1000, 100000), 2))),
                status=random.choice(statuses),
                description=fake.paragraph(nb_sentences=3),
            )

        self.stdout.write(self.style.SUCCESS(f"Successfully seeded {count} projects!"))
