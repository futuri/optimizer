from django.core.management.base import BaseCommand
from haixun.services.xml.generator import XMLGenerator
from haixun.services.access.generator import AccessGenerator
from haixun.tasks.baropt import BarOpt as BarOptTask

class Command(BaseCommand):
    help = 'Generar XML para Haixun'

    def handle(self, *args, **kwargs):
        attrs = {
            'orderID': 'O001',
            'orderName': 'O001',
            'productNumber': '01',
            'dealerName': 'SAVEC',
            'customerName': 'Heber'
        }

        # TODO: volver analizar los cantos, no estoy seguro si es correcto
        lines = [
            [10, (450, 600), "", (1, 1, 1, 1), "Chaflan",
                # Puntos
                    (#[(x1,y1),(x2,y2), arcDirection]
                    [(0, 0), (600, 0), 0, 0],
                    [(600, 0), (600, -200), 0, 0],
                    [(600, -200), (300, -450), 0, 0],
                    [(300, -450), (0, -450), 0, 0],
                    [(0, -450), (0, 0), 0, 0]
                ),
                # Perforaciones
                (
                    #[(x,y),diameter, depth]
                    [(50, -70), 8, 18],
                    [(50, -220), 8, 18],
                    [(50, -370), 8, 18]
                ),
                # Ranuras
                [
                    #[positionSide, (slottingStartX, slottingStartY), (slottingEndX, slottingEndY), (slottingWidth, slottingDepth), slottingFlag]
                    [1, (150, -70), (150, -370), (10, 2), 0],
                    [1, (200, -70), (200, -370), (10, 5), 1],
                    [1, (250, -70), (250, -370), (10, 10), 2]
                ]
            ],
            [1, (450, 600), "有纹理", (0, 1, 1, 0), "Radio simple",
                (
                    [(0, 0), (600, 0), 0, 0],
                    [(600, 0), (600, -250), 0, 0],
                    [(600, -250), (300, -450), 1, 300],
                    [(300, -450), (0, -450), 0, 0],
                    [(0, -450), (0, 0), 0, 0]
                ),
                None,
                None
            ],
            [1, (450, 600), "有纹理", (0, 0, 0, 0), "Radio doble",
                (
                    [(0, 0), (600, 0), 0, 0],
                    [(600, 0), (600, -150), 0, 0],
                    [(600, -150), (400, -450), 1, 300],
                    [(400, -450), (300, -450), 0, 0],
                    [(300, -450), (0, -250), 1, 300],
                    [(0, -250), (0, 0), 0, 0]
                ),
                None,
                None
            ],
            [1, (450, 600), "有纹理", (1, 1, 1, 1), "Circunferencia",
                (
                    [(0, -225), (225, 0), 1, 225],
                    [(225, 0), (450, -225), 1, 225],
                    [(450, -225), (225, -450), 1, 225],
                    [(225, -450), (0, -225), 1, 225]
                ),
                None,
                None
            ],
            [1, (450, 600), "有纹理", (1, 1, 1, 1), "Bota",
                (
                    [(0, 0), (600, 0), 0, 0],
                    [(600, 0), (600, -200), 0, 0],
                    [(600, -200), (300, -200), 0, 0],
                    [(300, -200), (300, -450), 0, 0],
                    [(300, -450), (0, -450), 0, 0],
                    [(0, -450), (0, 0), 0, 0]
                ),
                None,
                None
            ],
            [1, (450, 600), "有纹理", (1, 1, 1, 1), "Jalador",
                (
                    [(0, 0), (225, 0), 0, 0],
                    [(225, 0), (255, -30), 2, 30],
                    [(255, -30), (345, -30), 0, 0],
                    [(345, -30), (375, 0), 2, 30],
                    [(375, 0), (600, 0), 0, 0],
                    [(600, 0), (600, -450), 0, 0],
                    [(600, -450), (0, -450), 0, 0],
                    [(0, -450), (0, 0), 0, 0]
                ),
                None,
                None
            ],
            [1, (500, 480), "有纹理", (1, 1, 1, 1), "L side plate", None, None, None],
            [1, (500, 480), "有纹理", (1, 1, 1, 1), "R side plate", None, None, None],
            [1, (464, 480), "有纹理", (1, 1, 1, 1), "Thick back plate-4hole-backwards", None, None, None],
            [1, (480, 464), "有纹理", (1, 1, 1, 1), "Bottom plate", None, None, None],
            [1,  (80, 464), "有纹理", (1, 1, 1, 1), "F skirt plate", None, None, None],
            [1, (480, 464), "有纹理", (1, 1, 1, 1), "Cross plate-3 in 1", None, None, None],
            [1, (390, 412), "有纹理", (0, 0, 0, 0), "Drawer bottom", None, None, None],
        ]

        xml = XMLGenerator.build(attrs, lines)

        with open("OPT1.xml", "wb") as f:
            f.write(xml)

        BarOptTask.optimize.delay("OPT1")
        BarOptTask.optimize.delay("OPT1")


        lines = [

            [1, (450, 600), "有纹理", (0, 0, 0, 0), "Radio doble",
                (
                    [(0, 0), (600, 0), 0, 0],
                    [(600, 0), (600, -150), 0, 0],
                    [(600, -150), (400, -450), 1, 300],
                    [(400, -450), (300, -450), 0, 0],
                    [(300, -450), (0, -250), 1, 300],
                    [(0, -250), (0, 0), 0, 0]
                ),
                None,
                None
            ],

            [1, (450, 600), "有纹理", (1, 1, 1, 1), "Bota",
                (
                    [(0, 0), (600, 0), 0, 0],
                    [(600, 0), (600, -200), 0, 0],
                    [(600, -200), (300, -200), 0, 0],
                    [(300, -200), (300, -450), 0, 0],
                    [(300, -450), (0, -450), 0, 0],
                    [(0, -450), (0, 0), 0, 0]
                ),
                None,
                None
            ],
            [1, (390, 412), "有纹理", (0, 0, 0, 0), "Drawer bottom", None, None, None],
        ]

        xml = XMLGenerator.build(attrs, lines)

        with open("OPT2.xml", "wb") as f:
            f.write(xml)
        BarOptTask.optimize.delay("OPT2")
        BarOptTask.optimize.delay("OPT2")


        self.stdout.write(self.style.SUCCESS('Generado y guardado'))