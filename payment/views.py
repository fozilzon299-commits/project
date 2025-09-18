import stripe
from django.shortcuts import render, redirect
from .models import Customer, Order, CartProduct
from .utils import CartForAuthenticated, get_cart_info
from .forms import CustomerForm, ShippingForm
from django.conf import settings
from django.urls import reverse


def cart_view(request):
    cart_info = get_cart_info(request)
    context = {
        'title': 'Моя корзина',
        'order': cart_info['order'],
        'products': cart_info['products'],
        'cart_total_price': cart_info['cart_total_price'],
        'cart_total_quantity': cart_info['cart_total_quantity'],
    }
    return render(request, 'cart.html', context)


def add_product_in_cart(request, product_id, action, color=None, size=None, quantity=1):
    if request.user.is_authenticated:
        CartForAuthenticated(
            request=request,
            product_id=product_id,
            quantity=quantity,
            action=action,
            color=color,
            size=size
        )
    return redirect(request.META.get('HTTP_REFERER', 'index_path'))


def delete_product_cart(request, order_id, product_id, quantity, color=None, size=None, added_at=None):
    if color == 'None':
        color = None
    if size == 'None':
        size = None

    try:
        cart_product = CartProduct.objects.get(
            order_id=order_id,
            product_id=product_id,
            quantity=quantity,
            color=color,
            size=size,
        )
        cart_product.delete()
    except CartProduct.DoesNotExist:
        pass

    return redirect('cart_path')


def checkout_view(request):
    if request.user.is_authenticated:
        cart_info = get_cart_info(request)
        context = {
            'title': 'Оформления заказа',
            'order': cart_info['order'],
            'products': cart_info['products'],
            'customer_form': CustomerForm(),
            'shipping_form': ShippingForm()
        }
        return render(request, 'checkout.html', context)

stripe.api_key = settings.STRIPE_SECRET_KEY

def create_checkout_session(request):
    if request.method == 'POST':
        user_cart = CartForAuthenticated(request)
        cart_info = user_cart.get_cart_info()

        customer_form = CustomerForm(data=request.POST)
        if customer_form.is_valid():
            customer = Customer.objects.get(user=request.user)
            customer.first_name = customer_form.cleaned_data.get('first_name')
            customer.last_name = customer_form.cleaned_data.get('last_name')
            customer.phone = customer_form.cleaned_data.get('phone')
            customer.email = customer_form.cleaned_data.get('email')
            customer.save()


        shipping_form = ShippingForm(data=request.POST)
        if shipping_form.is_valid():
            shipping = shipping_form.save(commit=False)
            shipping.customer = customer
            shipping.order = cart_info['order']
            shipping.save()

        total_price = cart_info.get('cart_total_price', 0)

        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[
                {
                    'price_data': {
                        'currency': 'usd',
                        'product_data': {'name': 'Тестовая оплата на сайте'},
                        'unit_amount': int(total_price * 100),
                    },
                    'quantity': 1,
                }
            ],
            mode='payment',
            success_url=request.build_absolute_uri(reverse('success_path')),
            cancel_url=request.build_absolute_uri(reverse('success_path')),
        )

        return redirect(session.url, 303)

def success_view(request):
    if request.user.is_authenticated:
        user_cart = CartForAuthenticated(request)
        user_cart.clean_cart()
    return render(request, 'success.html')
