from pages.models import Product
from .models import Customer, Order, CartProduct

class CartForAuthenticated:
    def __init__(self, request, product_id=None, quantity=1, action=None, color=None, size=None):
        self.user = request.user
        self.request = request

        if product_id and action:
            self.add_or_delete(
                product_id=product_id,
                quantity=quantity,
                color=color,
                size=size,
                action=action
            )

    def get_cart_info(self):
        customer, _ = Customer.objects.get_or_create(user=self.user)
        order, _ = Order.objects.get_or_create(customer=customer, is_completed=False)
        cart_products = order.cartproduct_set.all()

        return {
            'order': order,
            'products': cart_products,
            'cart_total_price': order.get_cart_total_price,
            'cart_total_quantity': order.get_cart_total_quantity,
        }

    def add_or_delete(self, product_id, action, quantity=None, color=None, size=None):
        order = self.get_cart_info()['order']
        product = Product.objects.get(pk=product_id)
        try:
            quantity = int(quantity) if quantity else 1
        except (TypeError, ValueError):
            quantity = 1

        cart_product, created = CartProduct.objects.get_or_create(
            order=order,
            product=product,
            color=color,
            size=size
        )

        if action == 'add' and product.in_stock > 0:
            cart_product.quantity += quantity
            product.in_stock -= quantity
        elif action == 'remove':
            cart_product.quantity -= quantity
            product.in_stock += quantity

        product.save()

        if cart_product.quantity > 0:
            cart_product.save()
        else:
            cart_product.delete()

    def clean_cart(self):
        order = self.get_cart_info()['order']
        order_product = order.cartproduct_set.all()
        for product in order_product:
            product.delete()

        order.save()

def get_cart_info(request):
    if request.user.is_authenticated:
        cart = CartForAuthenticated(request)
        return cart.get_cart_info()
    return {
        'order': None,
        'products': [],
        'cart_total_price': 0,
        'cart_total_quantity': 0
    }
