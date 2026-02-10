from django.core.management.base import BaseCommand
from faker import Faker
from accounts.models import User
import random


class Command(BaseCommand):
    help = "Seed the User table with fake data"

    def add_arguments(self, parser):
        parser.add_argument(
            "--count", type=int, default=100, help="Number of Users to create"
        )
        parser.add_argument(
            "--password",
            type=str,
            default="password123",
            help="Default password for seeded users",
        )

    def handle(self, *args, **options):
        fake = Faker()
        count = options["count"]
        password = options["password"]

        self.stdout.write(self.style.NOTICE(f"Seeding {count} fake Users..."))

        created_count = 0
        for _ in range(count):
            first_name = fake.first_name()
            last_name = fake.last_name()
            email = fake.unique.email()

            # Ethiopian phone number format: +251955356489
            # Regex: r"^\+251\d{9}$"
            phone_number = f"+251{random.randint(900000000, 999999999)}"

            try:
                User.objects.create_user(
                    email=email,
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                    phone_number=phone_number,
                )
                created_count += 1
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error creating user {email}: {e}"))

        self.stdout.write(
            self.style.SUCCESS(f"Successfully seeded {created_count} Users!")
        )
