from django.db import models
from django.contrib.auth.models import User
from pages.models import Product


class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=250)
    email = models.EmailField(max_length=250)

    def __str__(self):
        return f'{self.first_name} --- {self.last_name}'

class ShippingAddress(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    name_company = models.CharField(max_length=250, blank=True, null=True)
    city_or_region = models.ForeignKey('CityOrRegion', on_delete=models.CASCADE)
    address_part_one = models.CharField(max_length=250)
    address_part_two = models.CharField(max_length=250, blank=True, null=True)
    town_city = models.CharField(max_length=250)
    state = models.ForeignKey('State', on_delete=models.CASCADE)
    zip_code = models.CharField(max_length=250)
    order_notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f'{self.address_part_one} {self.address_part_two}'



class CityOrRegion(models.Model):
    name = models.CharField(max_length=250)

    def __str__(self):
        return self.name


class State(models.Model):
    name = models.CharField(max_length=250)

    def __str__(self):
        return self.name



class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now=True)
    is_completed = models.BooleanField(default=False)
    is_shipping = models.BooleanField(default=False)

    def __str__(self):
        return f'№ {self.pk}'


    @property
    def get_cart_total_quantity(self):
        cart_products = self.cartproduct_set.all()
        total_quantity = sum([product.quantity for product in cart_products])
        return total_quantity

    @property
    def get_cart_total_price(self):
        cart_products = self.cartproduct_set.all()
        total_price = sum([product.get_total_price for product in cart_products])
        return total_price

class CartProduct(models.Model):
    order = models.ForeignKey('Order', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    color = models.CharField(max_length=50, null=True, blank=True)
    size = models.CharField(max_length=50, null=True, blank=True)
    added_at = models.DateTimeField(auto_now_add=True)

    @property
    def get_total_price(self):
        if not self.product:
            return 0
        if self.product.discount <= 0:
            return float(self.product.price) * self.quantity
        return float(self.product.price) * (1 - self.product.discount / 100) * self.quantity

    def __str__(self):
        return f"{self.product.title} ({self.quantity})"

    @property
    def get_total_price(self):
        if not self.product:
            return 0
        if self.product.discount <= 0:
            return float(self.product.price) * self.quantity
        return float(self.product.price) * (1 - self.product.discount / 100) * self.quantity













