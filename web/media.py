"""Serve public catalog images and owner-authorized customer uploads."""

from pathlib import PurePosixPath

from django.core.files.storage import default_storage
from django.http import FileResponse, Http404
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from greek.models import CityDetail as GreekCity
from .models import CityDetail, Feeddback, Image, Order
from .uploads import IMAGE_TYPES


def customer_can_view(user, name):
    feedback = Feeddback.objects.filter(customer_photo=name)
    if feedback.filter(show=True, deleted=False).exists():
        return True
    if not user.is_authenticated:
        return False

    orders = Order.objects.filter(customer_photo=name)
    return (
        feedback.filter(user=user).exists()
        or orders.filter(user=user).exists()
        or (user.is_staff and user.has_perm("web.view_feeddback") and feedback.exists())
        or (user.is_staff and user.has_perm("web.view_order") and orders.exists())
    )


@never_cache
@require_safe
def image_file(request, name):
    parts = name.split("/")
    kind = IMAGE_TYPES.get(PurePosixPath(name).suffix.lower())
    if not kind or "\\" in name or any(part in {"", ".", ".."} for part in parts):
        raise Http404

    if parts[0] == "images":
        allowed = Image.objects.filter(image=name).exists()
    elif parts[0] == "cities":
        allowed = CityDetail.objects.filter(city_photo=name).exists() or GreekCity.objects.filter(city_photo=name).exists()
    elif parts[0] == "customer":
        allowed = customer_can_view(request.user, name)
    else:
        allowed = False
    if not allowed:
        raise Http404
    try:
        file = default_storage.open(name, "rb")
    except FileNotFoundError as error:
        raise Http404 from error
    return FileResponse(file, content_type=kind[1])
