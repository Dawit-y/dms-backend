from django.core.management.base import BaseCommand
from faker import Faker
from accounts.models import Product
import random
from decimal import Decimal


class Command(BaseCommand):
    help = "Seed the Product table with fake data"

    def add_arguments(self, parser):
        parser.add_argument(
            "--count", type=int, default=10, help="Number of Products to create"
        )

    def handle(self, *args, **options):
        fake = Faker()
        count = options["count"]

        self.stdout.write(self.style.NOTICE(f"Seeding {count} fake Products..."))

        for _ in range(count):
            Product.objects.create(
                name=fake.sentence(nb_words=3),
                price=Decimal(str(round(random.uniform(10, 1000), 2))),
                description=fake.paragraph(nb_sentences=2),
            )

        self.stdout.write(self.style.SUCCESS(f"Successfully seeded {count} Products!"))
