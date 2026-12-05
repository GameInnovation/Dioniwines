from django import template

from web.models import Image

register = template.Library()


@register.simple_tag
def wine_gallery_rows():
    images = [
        item for item in Image.objects.exclude(image__isnull=True).exclude(image="").order_by("pk")
        if item.image.storage.exists(item.image.name)
    ]
    return [images[index:index + 4] for index in range(0, len(images), 4)]
