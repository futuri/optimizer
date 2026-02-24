import os
import shutil
import time
import subprocess

from django.db import transaction

from baropt.models.batch import Batch as BaroptBatchModel
from baropt.models.batch import Outrecs as BaroptOutrecsModel
from baropt.models.batch import Optsolution as BaroptOptsolutionModel
from baropt.models.batch import Inputpminfo as BaroptInputpminfoModel
import msvcrt

from haixun.models.batch import Batch as HaixunBatchModel
from haixun.models.batch import Convertoutrecs as HaixunConvertoutrecsModel
from haixun.models.batch import Inputominfo as HaixunInputominfoModel
from haixun.models.batch import Inputpminfo as HaixunInputpminfoModel
from haixun.models.batch import Optsolution as HaixunOptSolutionModel
from haixun.models.batch import Optsolutionstatics as HaixunOptsolutionstaticsModel
from haixun.models.batch import Orderinfo as HaixunOrderinfoModel
from haixun.models.batch import Outrecs as HaixunOutrecsModel
from haixun.models.batch import Plateinfo as HaixunPlateinfoModel
from haixun.models.batch import Pmproduceinfo as HaixunPmproduceinfoModel
from haixun.models.batch import Pmproduceinfoyx as HaixunPmproduceinfoyxModel
from haixun.models.batch import Staticomgcodedxf as HaixunStaticomgcodedxfModel
from baropt.models.batch import Pmproduceinfo as BaroptPmproduceinfoModel

class BatchUtil:

    @staticmethod
    def is_file_available(path):
        if not path:
            return False
        if not os.path.exists(path):
            return True

        try:
            with open(path, "rb") as handle:
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        except (OSError, PermissionError):
            return False

        return True

    @staticmethod
    def to_dict(instance, exclude=None):
        exclude = set(exclude or [])
        data = {}
        for field in instance._meta.concrete_fields:
            name = field.name
            if name in exclude:
                continue
            data[name] = getattr(instance, name)
        return data

    @staticmethod
    def queryset(source_queryset, target_model, target_batch_id, target_db="default"):
        cloned_rows = []
        for source in source_queryset:
            payload = BatchUtil.to_dict(source, exclude={"id"})
            payload["batchid"] = target_batch_id
            cloned_rows.append(target_model(**payload))

        target_manager = target_model.objects.using(target_db)
        target_manager.filter(batchid=target_batch_id).delete()
        time.sleep(0.2)  # Esperar a que termine el delete
        
        if cloned_rows:
            target_manager.bulk_create(cloned_rows)
            time.sleep(0.2)  # Esperar a que guarde los datos

    @staticmethod
    def clone(project_id):
        """Replica los datos del batch y tablas asociadas desde Haixun hacia Baropt."""
        haixun_batch = (
            HaixunBatchModel.objects.using("batch")
            .filter(batchremark=f"OPT{project_id}")
            .first()
        )

        if not haixun_batch:
            raise HaixunBatchModel.DoesNotExist(
                f"No se encontró un batch en Haixun con batchremark OPT{project_id}."
            )

        batch_defaults = BatchUtil.to_dict(haixun_batch, exclude={"id"})

        with transaction.atomic(using="default"):
            baropt_batch, _ = BaroptBatchModel.objects.using(
                "default"
            ).update_or_create(
                batchremark=batch_defaults.get("batchremark"), defaults=batch_defaults
            )
            time.sleep(0.2)  # Esperar a que guarde el batch

            BatchUtil.queryset(
                HaixunOutrecsModel.objects.using("batch").filter(
                    batchid=haixun_batch.id
                ),
                BaroptOutrecsModel,
                baropt_batch.id,
                target_db="default",
            )
            time.sleep(0.2)  # Esperar a que guarde Outrecs

            BatchUtil.queryset(
                HaixunOptSolutionModel.objects.using("batch").filter(
                    batchid=haixun_batch.id
                ),
                BaroptOptsolutionModel,
                baropt_batch.id,
                target_db="default",
            )
            time.sleep(0.2)  # Esperar a que guarde Optsolution

            BatchUtil.queryset(
                HaixunInputpminfoModel.objects.using("batch").filter(
                    batchid=haixun_batch.id
                ),
                BaroptInputpminfoModel,
                baropt_batch.id,
                target_db="default",
            )
            time.sleep(0.2)  # Esperar a que guarde Inputpminfo

        return baropt_batch

    @staticmethod
    def count_baropt_processes():
        """Cuenta procesos BarOpt.exe activos."""
        try:
            result = subprocess.run(
                ['tasklist', '/FI', 'IMAGENAME eq BarOpt.exe', '/FO', 'CSV', '/NH'],
                capture_output=True,
                text=True,
                timeout=5
            )
            lines = [l for l in result.stdout.strip().split('\n') if 'BarOpt.exe' in l]
            return len(lines)
        except:
            return 0

    @staticmethod
    def clean(project_id):
        # No limpiar si hay más de un proceso BarOpt.exe activo
        if BatchUtil.count_baropt_processes() > 1:
            return

        backup_path = os.getenv("MDB1_DATABASE_BACKUP", "C:\\core\\.bin\\Backup\\Batch.mdb")
        target_path = os.getenv("MDB1_DATABASE")

        # Validar que las rutas no sean None
        if not backup_path or not target_path:
            return

        if not BatchUtil.is_file_available(target_path):
            #BatchUtil.delete(project_id)
            return

        try:
            shutil.copy2(backup_path, target_path)
        except OSError:
            #BatchUtil.delete(project_id)
            return

    @staticmethod
    def check():
        backup_path = os.getenv("MDB1_DATABASE_BACKUP", "C:\\core\\.bin\\Backup\\Batch.mdb")
        target_path = os.getenv("MDB1_DATABASE")

        # Validar que las rutas no sean None
        if not backup_path or not target_path:
            return

        if not BatchUtil.is_file_available(target_path):
            return

        if not os.path.exists(target_path):
            try:
                shutil.copy2(backup_path, target_path)
            except OSError:
                pass
            return

        try:
            with open(target_path, "rb") as f:
                f.read(1)
        except (OSError, IOError):
            try:
                shutil.copy2(backup_path, target_path)
            except OSError:
                pass

    def delete(project_id):
        # Obtengo el id
        batch = HaixunBatchModel.objects.using('batch').filter(batchremark=f"OPT{project_id}").first()

        if batch:
            HaixunConvertoutrecsModel.objects.using('batch').filter(batchid=batch.id).delete()
            HaixunInputominfoModel.objects.using('batch').filter(batchid=batch.id).delete()
            HaixunInputpminfoModel.objects.using('batch').filter(batchid=batch.id).delete()
            HaixunOptSolutionModel.objects.using('batch').filter(batchid=batch.id).delete()
            HaixunOptsolutionstaticsModel.objects.using('batch').filter(batchid=batch.id).delete()
            HaixunOrderinfoModel.objects.using('batch').filter(batchid=batch.id).delete()
            HaixunOutrecsModel.objects.using('batch').filter(batchid=batch.id).delete()
            HaixunPlateinfoModel.objects.using('batch').filter(batchid=batch.id).delete()
            HaixunPmproduceinfoModel.objects.using('batch').filter(batchid=batch.id).delete()
            HaixunPmproduceinfoyxModel.objects.using('batch').filter(batchid=batch.id).delete()
            HaixunStaticomgcodedxfModel.objects.using('batch').filter(batchid=batch.id).delete()
            HaixunBatchModel.objects.using('batch').filter(id=batch.id).delete()

    def create(project, optimization, raw):
        batch_data = raw.get("batch", {})
        opt_solutions_data = raw.get("opt_solutions", [])

        batch = BaroptBatchModel.objects.create(
            batchname=batch_data.get("batch_name"),
            batchsavetime=batch_data.get("batch_save_time"),
            batchremark=f"OPT{optimization.id}",
            accountid=batch_data.get("account_id"),
        )

        solutions = []
        for sol in opt_solutions_data:
            solutions.append(BaroptOptsolutionModel(
                originmatinfo=sol.get("origin_mat_info"),
                lscutsolution=sol.get("ls_cut_solution"),
                yuliao=sol.get("yu_liao"),
                origmatusenum=sol.get("orig_mat_use_num"),
                userate=sol.get("use_rate"),
                batchid=batch.id,
                originmatcolor=sol.get("origin_mat_color"),
            ))
        BaroptOptsolutionModel.objects.bulk_create(solutions)

        input_pminfo_data = raw.get("input_pm_info", [])
        input_pminfo_list = []
        for pm in input_pminfo_data:
            input_pminfo_list.append(BaroptInputpminfoModel(
                orderno=pm.get("order_no"),
                name=pm.get("name"),
                width=pm.get("width"),
                height=pm.get("height"),
                thickness=pm.get("thickness"),
                num=pm.get("num"),
                makemodel=pm.get("make_model"),
                cutwidth=pm.get("cut_width"),
                sglcabinet=pm.get("sgl_cabinet"),
                isnotxuanz=pm.get("is_not_xuan_z"),
                color=pm.get("color"),
                barcode=pm.get("bar_code"),
                barcode1=pm.get("bar_code1"),
                remark=pm.get("remark"),
                remark1=pm.get("remark1"),
                remark2=pm.get("remark2"),
                pmid=pm.get("pm_id"),
                batchid=batch.id,
                dealername=pm.get("dealer_name"),
            ))
        BaroptInputpminfoModel.objects.bulk_create(input_pminfo_list)

        outrecs_data = raw.get("out_recs", [])
        outrecs_list = []
        for rec in outrecs_data:
            outrecs_list.append(BaroptOutrecsModel(
                orderno=rec.get("order_no"),
                name=rec.get("name"),
                width=rec.get("width"),
                height=rec.get("height"),
                thickness=rec.get("thickness"),
                num=rec.get("num"),
                makemodel=rec.get("make_model"),
                cutwidth=rec.get("cut_width"),
                sglcabinet=rec.get("sgl_cabinet"),
                isnotxuanz=rec.get("is_not_xuan_z"),
                color=rec.get("color"),
                barcode=rec.get("bar_code"),
                barcode1=rec.get("bar_code1"),
                remark=rec.get("remark"),
                remark1=rec.get("remark1"),
                remark2=rec.get("remark2"),
                vi=rec.get("vi"),
                pmid=rec.get("pm_id"),
                x=rec.get("x"),
                y=rec.get("y"),
                bitxuanzhuan=rec.get("bit_xuan_zhuan"),
                bitoverturn=rec.get("bit_overturn"),
                downcutpoint=rec.get("down_cut_point"),
                paiyno=rec.get("pai_y_no"),
                batchid=batch.id,
                dealername=rec.get("dealer_name"),
                paiyangmaxnum=rec.get("pai_yang_max_num"),
            ))
        BaroptOutrecsModel.objects.bulk_create(outrecs_list)

        pmproduceinfo_data = raw.get("pm_produce_info", [])
        pmproduceinfo_list = []
        for pp in pmproduceinfo_data:
            pmproduceinfo_list.append(BaroptPmproduceinfoModel(
                orderno=pp.get("order_no"),
                name=pp.get("name"),
                width=pp.get("width"),
                height=pp.get("height"),
                thickness=pp.get("thickness"),
                num=pp.get("num"),
                makemodel=pp.get("make_model"),
                cutwidth=pp.get("cut_width"),
                sglcabinet=pp.get("sgl_cabinet"),
                isnotxuanz=pp.get("is_not_xuan_z"),
                color=pp.get("color"),
                barcode=pp.get("bar_code"),
                barcode1=pp.get("bar_code1"),
                remark=pp.get("remark"),
                remark1=pp.get("remark1"),
                remark2=pp.get("remark2"),
                pmid=pp.get("pm_id"),
                bandingfront=pp.get("banding_front"),
                bandingback=pp.get("banding_back"),
                bandingleft=pp.get("banding_left"),
                bandingright=pp.get("banding_right"),
                batchid=batch.id,
                dealername=pp.get("dealer_name"),
                cabinetname=pp.get("cabinet_name"),
                orderid=pp.get("order_id"),
                sideflag=pp.get("side_flag"),
                bandingfronttype=pp.get("banding_front_type"),
                bandingbacktype=pp.get("banding_back_type"),
                bandinglefttype=pp.get("banding_left_type"),
                bandingrighttype=pp.get("banding_right_type"),
                bandingfrontaction=pp.get("banding_front_action"),
                bandingbackaction=pp.get("banding_back_action"),
                bandingleftaction=pp.get("banding_left_action"),
                bandingrightaction=pp.get("banding_right_action"),
            ))
        BaroptPmproduceinfoModel.objects.bulk_create(pmproduceinfo_list)