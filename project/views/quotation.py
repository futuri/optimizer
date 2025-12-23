from django.shortcuts import redirect
from django.views import View
from django.http import HttpResponse
from sale.models.bdferreteria import Pedido as PedidoModel


class QuotationPDFView(View):

    def get(self, request, optimization_id, project_id):

        pedido = PedidoModel.objects.using("ferretero").filter(proyecto_id=f"{optimization_id}-{project_id}").first()
        if not pedido:
            return HttpResponse("Pedido no encontrado", status=404)

        return redirect(f"http://sistema.savec.pe/pedido/pdfpedido/{pedido.id}.pdf", permanent=True)
