from django.core.management.base import BaseCommand
from haixun.services.pdf.build import BuildSVG
from haixun.models.batch import Batch as BatchModel, Edgeinfo as EdgeinfoModel, Outrecs as OutrecsModel


class Command(BaseCommand):
    help = 'Genera SVGs a partir de los registros de OutRecs'

    def handle(self, *args, **kwargs):
        using_alias = 'batch'
        project_id = '001'

        queryset = OutrecsModel.objects.using(using_alias).all()

        label = f'OPT{project_id}'
        batch = BatchModel.objects.using(using_alias).filter(batchremark=label).first()
        if not batch:
            self.stdout.write(self.style.WARNING(f'No se encontró batch con batchremark={label}.'))
            return

        queryset = queryset.filter(batchid=batch.id)

        as_dicts = queryset.values(
            'width',
            'height',
            'x',
            'y',
            'name',
            'remark2',
            'bitxuanzhuan',
            'paiyno',
            'color',
            'pmid',
            'makemodel',
        )

        def as_float(value, default=0.0):
            if value is None:
                return default
            try:
                return float(value)
            except (TypeError, ValueError):
                return default

        def as_int(value, default=0):
            if value is None:
                return default
            try:
                return int(value)
            except (TypeError, ValueError):
                return default

        def as_str(value, default=''):
            if value is None:
                return default
            return str(value)

        items = []
        for row in as_dicts:
            item = {
                'Width': as_float(row['width']),
                'Height': as_float(row['height']),
                'X': as_float(row['x']),
                'Y': as_float(row['y']),
                'Name': as_str(row['name']),
                'Remark2': as_str(row['remark2']),
                'BitXuanZhuan': as_int(row['bitxuanzhuan']),
                'PaiYNo': as_int(row['paiyno']),
                'Color': as_str(row['color']),
            }

            makemodel = as_str(row['makemodel']).strip()
            pmid = as_str(row['pmid']).strip()
            if makemodel and pmid:
                cuts = list(
                    EdgeinfoModel.objects.using(using_alias)
                    .filter(cutmodelid=pmid, batchid=batch.id)
                    .values(
                        'beginhorlx',
                        'beginverly',
                        'endhorlx',
                        'endverly',
                        'arcrlength',
                    )
                )
                if cuts:
                    item['Cuts'] = cuts

            items.append(item)

        print(f'Total items to process: {len(items)}')
        print(items)

        if not items:
            self.stdout.write(self.style.WARNING('No se encontraron registros en OutRecs con los filtros indicados.'))
            return

        self.stdout.write(self.style.SUCCESS(f'Generando SVG para {len(items)} registros de OutRecs...\n'))

        result = BuildSVG.generate(items)

        self.stdout.write(self.style.SUCCESS(f'\n✓ SVGs generados: {len(result)} páginas'))
        for page_num in sorted(result.keys()):
            self.stdout.write(f'  - Página {page_num}: {len(result[page_num])} caracteres')