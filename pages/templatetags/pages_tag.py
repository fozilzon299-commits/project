from django import template
from payment.models import CartProduct
from pages.models import ProductFavorite, Category, Tag, Brand
from payment.utils import get_cart_info

register = template.Library()


@register.simple_tag()
def status_favorite(user_id, product_id):
    return ProductFavorite.objects.filter(auth_id=user_id, product_id=product_id)


@register.simple_tag()
def get_categories():
    return Category.objects.all()


@register.simple_tag()
def get_brands():
    return Brand.objects.all()


@register.simple_tag()
def get_tags():
    return Tag.objects.all()


@register.simple_tag()
def query_transform(request, key, value):
    updated = request.GET.copy()
    updated[key] = value
    return updated.urlencode()


@register.simple_tag()
def get_sorters():
    return [
        ('title', 'Name (A-Z)'),
        ('-title', 'Name (Z-A)'),
        ('price', 'Price (Low-High)'),
        ('-price', 'Price (High-Low)'),
    ]


@register.simple_tag(takes_context=True)
def get_cart_products(context):
    request = context['request']
    user = request.user
    if user.is_authenticated:
        return CartProduct.objects.filter(order__customer__user=user)
    return []

