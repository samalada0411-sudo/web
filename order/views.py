from django.http import HttpResponse
from django.views import View

from order. models import Order

# Create your views here.
class ShowOrderView(View):
    def get(self, request, *args, **kwargs):
        orders = Order.objects.all()

        result = ""
        for o in orders:
            result += f"Заказ #{o.id} — {o.restaurant} — {o.total_amount} ₽<br>"

        return HttpResponse(result)