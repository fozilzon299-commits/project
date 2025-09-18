from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from .models import Category, Tag, Product, ProductFavorite, Color, Size, ProductColor, ProductSize
from .forms import LoginForm, RegisterForm, AddToCartForm
from payment.utils import CartForAuthenticated
from django.contrib.auth.models import User

from django.core.paginator import Paginator
from django.db.models import ExpressionWrapper, F, FloatField


from django.core.paginator import Paginator
from django.db.models import F, FloatField, ExpressionWrapper
from django.shortcuts import render
from .models import Product


class ProductFilter:
    def __init__(self, request, queryset):
        self.request = request
        self.queryset = queryset

    def filter_by_category(self):
        category = self.request.GET.get('category')
        if category:
            self.queryset = self.queryset.filter(category__id=category)
        return self  # возвращаем self, чтобы можно было чейнить

    def filter_by_brand(self):
        brand = self.request.GET.get('brand')
        if brand:
            self.queryset = self.queryset.filter(brand__id=brand)
        return self

    def filter_by_tag(self):
        tag = self.request.GET.get('tag')
        if tag:
            self.queryset = self.queryset.filter(tags__id=tag)
        return self

    def filter_by_price(self):
        price = self.request.GET.get('price')

        # считаем цену с учётом скидки
        self.queryset = self.queryset.annotate(
            discount_price=ExpressionWrapper(
                F('price') - F('price') * F('discount') / 100.0,
                output_field=FloatField()
            )
        )

        if price:
            if price == '0_10':
                self.queryset = self.queryset.filter(discount_price__lt=10)
            elif price == '10_20':
                self.queryset = self.queryset.filter(discount_price__gte=10, discount_price__lt=20)
            elif price == '20_30':
                self.queryset = self.queryset.filter(discount_price__gte=20, discount_price__lt=30)
            elif price == '30_40':
                self.queryset = self.queryset.filter(discount_price__gte=30, discount_price__lt=40)
            elif price == '40_50':
                self.queryset = self.queryset.filter(discount_price__gte=40, discount_price__lt=50)
            elif price == 'more_50':
                self.queryset = self.queryset.filter(discount_price__gt=50)

        return self

    def sort_by(self):
        sort = self.request.GET.get('sort')
        if sort:

            self.queryset = self.queryset.order_by(sort)
        return self

    def paginate(self, per_page=9):
        page = self.request.GET.get('page', 1)
        paginator = Paginator(self.queryset, 1)
        return paginator.get_page(page)

    def get_queryset(self):
        return self.queryset


def shop_view(request):
    products = Product.objects.all()
    products_filter = (
        ProductFilter(request, products)
        .filter_by_category()
        .filter_by_brand()
        .filter_by_tag()
        .filter_by_price()
        .sort_by()
    )

    paginated_products = products_filter.paginate()

    context = {
        'products': paginated_products
    }
    return render(request, 'shop.html', context)


def index_view(request):
    tags = Tag.objects.all()
    best_products = Product.objects.order_by('-sales')[:6]
    context = {
        'title': 'Главная страница',
        'tags': tags,
        'products': best_products,
    }
    return render(request, 'index.html', context)


def single_product(request, id):
    try:
        product = Product.objects.get(id=id)
    except Product.DoesNotExist:
        return render(request, 'error.html', {"message": "Товар не найден"})

    if request.method == "POST":
        form = AddToCartForm(product, data=request.POST)
        if form.is_valid():
            color_obj = form.cleaned_data.get('color')
            size_obj = form.cleaned_data.get('size')
            quantity = form.cleaned_data.get('quantity')

            CartForAuthenticated(
                request=request,
                product_id=product.pk,
                quantity=quantity,
                action='add',
                color=color_obj.color.title if color_obj else None,
                size=size_obj.size.title if size_obj else None
            )
            return redirect('product_path', product.id)
    else:
        form = AddToCartForm(product)


    form.fields['color'].queryset = product.colors.all()
    form.fields['size'].queryset = product.sizes.all()

    context = {
        'title': product.title,
        'product': product,
        'form': form,
    }
    return render(request, 'single-product.html', context)




def login_view(request):
    if request.method == 'POST':
        login_form = LoginForm(data=request.POST)
        if login_form.is_valid():
            user = login_form.get_user()
            if user:

                login(request, user)
                return redirect('index_path')
            else:

                username = request.POST.get("username")
                password = request.POST.get("password")

                user = User.objects.create_user(username=username, password=password)
                login(request, user)
                return redirect('index_path')
        else:

            username = request.POST.get("username")
            password = request.POST.get("password")


            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password(password)
                user.save()
            login(request, user)
            return redirect('index_path')

    login_form = LoginForm()
    return render(request, "login.html", {"form": login_form})



def register_view(request):
    if request.method == 'POST':
        register_form = RegisterForm(data=request.POST)
        if register_form.is_valid():
            user = register_form.save()
            return redirect('index_path')
        else:
            return redirect('account_path')


def logout_view(request):
    logout(request)
    return redirect('index_path')


def account_view(request):
    login_form = LoginForm()
    register_form = RegisterForm()
    context = {
        'login_form': login_form,
        'register_form': register_form,
    }
    return render(request, 'account.html', context)


def favorite_activate(request, product_pk):
    user = request.user
    product = Product.objects.get(id=product_pk)
    favorite = ProductFavorite.objects.filter(auth=user, product=product).first()

    if favorite:
        favorite.delete()
    else:
        ProductFavorite.objects.create(auth=user, product=product)

    return redirect(request.META.get('HTTP_REFERER', 'index_path'))


def favorite_view(request):
    user = request.user
    favorite_list = ProductFavorite.objects.filter(auth=user)
    context = {
        'favorite_list': favorite_list,
    }
    return render(request, 'wishlist.html', context)
