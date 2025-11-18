import csv

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from lists.models import Item

BASE_DIR = settings.BASE_DIR


class Command(BaseCommand):
    help = 'populates db with frequently used items'
    model_name = Item
    objects = []

    def add_arguments(self, parser):
        parser.add_argument('filename', type=str, help='filename for csv file')

    def get_current_app_path(self):
        return BASE_DIR / 'lists/management/commands'

    def get_csv_file(self, filename):
        app_path = self.get_current_app_path()
        return app_path / filename

    def row_process(self, row):
        data = {}
        data['name'] = row[0]
        # data['category'] = row[1]
        return self.model_name(**data)

    def insert_to_db(self):
        try:
            self.model_name.objects.bulk_create(self.objects)
        except Exception as e:
            raise CommandError(
                f'Error in inserting items to db: {str(e)}'
            )

    def clear_model(self):
        try:
            self.model_name.objects.all().delete()
        except Exception as e:
            raise CommandError(
                f'Error in clearing {self.model_name}: {str(e)}'
            )

    def handle(self, *args, **kwargs):
        filename = kwargs['filename']
        self.stdout.write(self.style.SUCCESS(f'Processing {filename}'))
        file_path = self.get_csv_file(filename)
        line_count = 1

        try:
            csv_file = open(file_path, encoding='utf-8')
        except FileNotFoundError:
            raise CommandError(f'File {file_path} does not exist')

        csv_reader = csv.reader(csv_file, delimiter=',')

        self.clear_model()

        for num, row in enumerate(csv_reader, start=1):
            if row != '' and line_count >= 1:
                if num == 1:
                    continue
                new_item = self.row_process(row)
                self.objects.append(new_item)

            line_count += 1

        csv_file.close()
        self.insert_to_db()

        self.stdout.write(
            self.style.SUCCESS(
                f'{line_count} entries added to {self.model_name.__name__}'
            )
        )
