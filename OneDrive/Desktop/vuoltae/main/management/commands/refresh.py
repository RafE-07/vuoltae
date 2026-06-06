from django.core.management.base import BaseCommand
from main.content_generator import refresh_all_content

class Command(BaseCommand):
    help = 'Refresh news, knowledge, and quotes'

    def handle(self, *args, **options):
        refresh_all_content()
        self.stdout.write(self.style.SUCCESS('Content refreshed'))