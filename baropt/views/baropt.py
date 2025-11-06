from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.clickjacking import xframe_options_exempt
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from baropt.models.batch import Batch as BatchModel, Outrecs as OutrecsModel, Optsolution as OptsolutionModel, Inputpminfo as InputpminfoModel, Pmproduceinfo as PmproduceinfoModel
from baropt.models.batch import BatchSerializer, OutrecsSerializer, OptsolutionSerializer, InputpminfoSerializer, PmproduceinfoSerializer
from rest_framework import status

@method_decorator(csrf_exempt, name='dispatch')
class BaroptView(View):

    def get(self, request, id):

        try:
            # Consultar Batch
            batch = BatchModel.objects.using('default').filter(batchremark=f"OPT{id}").first()

            if not batch:
                return JsonResponse({"error": "Batch no encontrado"}, status=status.HTTP_404_NOT_FOUND)

            # Consultar Outrecs relacionados
            outrecs = OutrecsModel.objects.using('default').filter(batchid=batch.id)

            # Consultar Optsolution relacionados
            optsolutions = OptsolutionModel.objects.using('default').filter(batchid=batch.id)

            # Consultar Inputpminfo relacionados
            inputpminfos = InputpminfoModel.objects.using('default').filter(batchid=batch.id)

            # Consultar Pmproduceinfo relacionados
            pmproduceinfos = PmproduceinfoModel.objects.using('default').filter(batchid=batch.id)

            data = {
                "batch": BatchSerializer(batch).data,
                "outrecs": OutrecsSerializer(outrecs, many=True).data,
                "optsolutions": OptsolutionSerializer(optsolutions, many=True).data,
                #"inputpminfos": InputpminfoSerializer(inputpminfos, many=True).data,
                #"pmproduceinfos": PmproduceinfoSerializer(pmproduceinfos, many=True).data,
            }

            return JsonResponse(data, status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def post(self, request):
        return JsonResponse({"message": "Optimización en proceso"}, status=status.HTTP_202_ACCEPTED)
