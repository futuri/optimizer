from haixun.models.batch import Batch as BatchModel
from haixun.models.edgeinfo import Edgeinfo as EdgeinfoModel
from haixun.models.inputpminfo import Inputpminfo as InputpminfoModel
from haixun.models.inputominfo import Inputominfo as InputominfoModel
from haixun.models.outrecs import Outrecs as OutrecsModel
from haixun.models.orderinfo import Orderinfo as OrderinfoModel
from datetime import datetime
import uuid

class AccessGenerator:

    @staticmethod
    def build(attrs, lines):
        batch_uuid = uuid.uuid4().hex
        order_name = attrs.get('orderName', 'Default Batch'),
        customer_name = attrs.get('customerName', 'Default Customer')
        default_height = 18

        BatchModel.objects.using('batch').create(
            batchname=str(order_name),
            batchsavetime=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            batchremark=attrs.get('batchremark', ''),
            accountid=batch_uuid
        )

        batch = BatchModel.objects.using('batch').filter(accountid=batch_uuid).first()

        InputominfoModel.objects.using('batch').create(
            name="board",
            width=2440,
            height=2150,
            thickness=default_height,
            color='blanco',
            num=9999,
            batchid=batch.id
        )

        OrderinfoModel.objects.using('batch').create(
            orderid=batch_uuid,
            ordername=order_name,
            productnumber=attrs.get('productNumber', '01'),
            dealername=attrs.get('dealerName', 'SAVEC'),
            customername=customer_name,
            batchid=batch.id
        )

        counter = 0
        for idx, line in enumerate(lines):
            counter += 1
            qty, size, mapsType, bandings, plateNickName, points, holes, slottings = line

            bb, br, bf, bl = bandings
            depth, width = size

            d = depth + bb + br
            w = width + bf + bl

            mid = f"{batch_uuid}-{counter:03}"

            InputpminfoModel.objects.using('batch').create(
                orderno=counter,
                name=plateNickName,
                width=round(w, 3),
                height=round(d, 3),
                thickness=default_height,
                num=qty,
                makemodel="",
                remark=order_name,
                remark1=customer_name,
                remark2=f"long-{bb:.3f} long-{br:.3f} short-{bf:.3f} short-{bl:.3f}",
                pmid=mid,
                dealername=attrs.get('dealername', 'SAVEC'),
                color='blanco',
                batchid=batch.id,
            )

            OutrecsModel.objects.using('batch').create(
                orderno=counter,
                name=plateNickName,
                width=round(w, 3),
                height=round(d, 3),
                thickness=default_height,
                num=qty,
                makemodel=mapsType,
                remark=order_name,
                remark1=customer_name,
                remark2=f"long-{bb:.3f} long-{br:.3f} short-{bf:.3f} short-{bl:.3f}",
                color='blanco',
                pmid=mid,
                dealername=attrs.get('dealername', 'SAVEC'),
                batchid=batch.id,
                x=0,
                y=0,
                paiyno=0,
                downcutpoint=0,
                bitxuanzhuan=0,
                bitoverturn=0,
            )

            if points is None:
                continue

            for (x1, y1), (x2, y2), arc, rad in points:

                edgecate = "直线"
                if arc == 1:
                    edgecate = "顺时针圆弧"
                elif arc == 2:
                    edgecate = "逆时针圆弧"

                EdgeinfoModel.objects.using('batch').create(
                    edgecate=edgecate,
                    beginhorlx=x1,
                    beginverly=y1,
                    endhorlx=x2,
                    endverly=y2,
                    arcrlength=rad if rad else 0,
                    cutdeepness=default_height,
                    batchid=batch.id,
                )

        print(batch.id)
        return True
