from django.core.management.base import BaseCommand
from haixun.services.pdf.build import BuildSVG


class Command(BaseCommand):
    help = 'Test SVG generation with sample data'

    def handle(self, *args, **kwargs):
        test_data = [
            {"Width": 300.0, "Height": 1900.0, "X": 3.0, "Y": 3.0, "Name": "no rotas 2", "Remark2": "long-3 long-1 short-5 short-2", "BitXuanZhuan": -1, "PaiYNo": 0, "Color": "591"},
            {"Width": 1900.0, "Height": 300.0, "X": 311.0, "Y": 3.0, "Name": "no rotas 2", "Remark2": "long-3 long-1 short-5 short-2", "BitXuanZhuan": 1, "PaiYNo": 0, "Color": "591"},
            {"Width": 1900.0, "Height": 300.0, "X": 311.0, "Y": 311.0, "Name": "no rotas 2", "Remark2": "long-3 long-1 short-5 short-2", "BitXuanZhuan": 1, "PaiYNo": 0, "Color": "591"},
            {"Width": 1900.0, "Height": 300.0, "X": 311.0, "Y": 619.0, "Name": "no rotas 2", "Remark2": "long-3 long-1 short-5 short-2", "BitXuanZhuan": 1, "PaiYNo": 0, "Color": "591"},
            {"Width": 1900.0, "Height": 300.0, "X": 311.0, "Y": 927.0, "Name": "no rotas 2", "Remark2": "long-3 long-1 short-5 short-2", "BitXuanZhuan": 1, "PaiYNo": 0, "Color": "591"},
            {"Width": 1900.0, "Height": 300.0, "X": 311.0, "Y": 1235.0, "Name": "no rotas 2", "Remark2": "long-3 long-1 short-5 short-2", "BitXuanZhuan": 1, "PaiYNo": 0, "Color": "591"},
            {"Width": 1900.0, "Height": 300.0, "X": 311.0, "Y": 1543.0, "Name": "no rotas 2", "Remark2": "long-3 long-1 short-5 short-2", "BitXuanZhuan": 1, "PaiYNo": 0, "Color": "591"},
            {"Width": 300.0, "Height": 1900.0, "X": 3.0, "Y": 3.0, "Name": "no rotas 2", "Remark2": "long-3 long-1 short-5 short-2", "BitXuanZhuan": -1, "PaiYNo": 1, "Color": "591"},
            {"Width": 1900.0, "Height": 300.0, "X": 311.0, "Y": 3.0, "Name": "no rotas 2", "Remark2": "long-3 long-1 short-5 short-2", "BitXuanZhuan": 1, "PaiYNo": 1, "Color": "591"},
            {"Width": 1900.0, "Height": 300.0, "X": 311.0, "Y": 311.0, "Name": "no rotas 2", "Remark2": "long-3 long-1 short-5 short-2", "BitXuanZhuan": 1, "PaiYNo": 1, "Color": "591"},
            {"Width": 1900.0, "Height": 300.0, "X": 311.0, "Y": 619.0, "Name": "no rotas 2", "Remark2": "long-3 long-1 short-5 short-2", "BitXuanZhuan": 1, "PaiYNo": 1, "Color": "591"},
            {"Width": 1900.0, "Height": 300.0, "X": 311.0, "Y": 927.0, "Name": "no rotas 2", "Remark2": "long-3 long-1 short-5 short-2", "BitXuanZhuan": 1, "PaiYNo": 1, "Color": "591"},
            {"Width": 500.0, "Height": 400.0, "X": 311.0, "Y": 1235.0, "Name": "rotar", "Remark2": "long-5 long-5 short-5 short-5", "BitXuanZhuan": 1, "PaiYNo": 1, "Color": "591"},
            {"Width": 400.0, "Height": 500.0, "X": 311.0, "Y": 1643.0, "Name": "rotar", "Remark2": "long-5 long-5 short-5 short-5", "BitXuanZhuan": -1, "PaiYNo": 1, "Color": "591"}
        ]

        self.stdout.write(self.style.SUCCESS('Generando SVG con datos de prueba...\n'))

        result = BuildSVG.generate(test_data)

        self.stdout.write(self.style.SUCCESS(f'\n✓ SVGs generados: {len(result)} páginas'))
        for page_num in sorted(result.keys()):
            self.stdout.write(f'  - Página {page_num}: {len(result[page_num])} caracteres')