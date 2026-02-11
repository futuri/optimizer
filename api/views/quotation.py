from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.clickjacking import xframe_options_exempt
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from haixun.services.xml.generator import XMLGenerator
from haixun.tasks.baropt import BarOpt as BarOptTask
from optimization.models.optimization import Optimization as OptimizationModel
from api.utils import json_to_lines, edgebanding, group_small_boards_data
import json
from django.conf import settings
import os
from django.utils.text import slugify
from optimization.models.config import Config as ConfigModel
import uuid
from project.models.panel import Panel as PanelModel
from project.models.project import Project as ProjectModel
from project.utils.panel import PanelsUtil, OrderUtil, delete_panel_key
import traceback
from project.tasks.conformity import ConformityTask
from haixun.utils.bdferreteria import BDFerreteriaUtil
from baropt.models.batch import Batch as BaroptBatchModel, Optsolution as BaroptOptsolutionModel, Inputpminfo as BaroptInputpminfoModel, Outrecs as BaroptOutrecsModel, Pmproduceinfo as BaroptPmproduceinfoModel

@method_decorator(csrf_exempt, name="dispatch")
class QuotationView(View):
    def get(self, request):
        # PARAMETRO
        project_id = request.GET.get("id")

        return JsonResponse({"message": "Cotizacion en proceso"}, status=202)

    def post(self, request):
        project = ""
        customer = ""

        project = ProjectModel.objects.create(
            name="",
            boards="",
            edges="",
        )
        optimization = OptimizationModel.objects.create(
            project=project.id,
            name=project,
            customer=customer,
            params="",
        )

        try:
            data = json.loads(request.body)
            #print(json.dumps(data, indent=2))
            batch_data = data.get("batch", {})
            opt_solutions_data = data.get("opt_solutions", [])

            batch = BaroptBatchModel.objects.create(
                batchname=batch_data.get("batch_name"),
                batchsavetime=batch_data.get("batch_save_time"),
                batchremark=batch_data.get("batch_remark"),
                accountid=batch_data.get("account_id"),
            )

            project.name = batch.batchremark
            project.save()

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

            input_pminfo_data = data.get("input_pm_info", [])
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

            outrecs_data = data.get("out_recs", [])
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

            pmproduceinfo_data = data.get("pm_produce_info", [])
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

            
            optimization.mark_preparing()
            directory = os.path.join(
                settings.BASE_DIR, "static", "optimization", str(optimization.id)
            )
            os.makedirs(directory, exist_ok=True)

            conformity_task_id = f"conformity_{optimization.id}_{project.id}"
            ConformityTask.generate.apply_async(
                args=(optimization.id, project.id),
                task_id=conformity_task_id,
                countdown=86400,
            )

            pedido = BDFerreteriaUtil.pedido(
                project_id=project.id, optimization=optimization, batch=batch
            )
            if pedido.get("status") == "success":
                optimization.mark_finished(order=pedido.id)
                ConformityTask.generate.apply_async(
                    args=(optimization.id, project.id),
                    task_id=f"conformity_{optimization.id}_{project.id}",
                )
            else:
                optimization.mark_failed(notes="Ocurrio un error al generar el pedido")

            return JsonResponse(
                {
                    "status": "success",
                    "project": project.id,
                    "optimization": optimization.id,
                    "batch_id": batch.id,
                },
                status=202,
            )

        except Exception as e:
            trace = traceback.format_exc()
            return JsonResponse(
                {"status": "error", "message": str(e), "trace": trace}, status=200
            )
