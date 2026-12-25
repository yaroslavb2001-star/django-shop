from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from .cart import Cart
from .models import Product
from .forms import OrderCreateForm
from .models import OrderItem


def product_list(request):
    products = Product.objects.filter(available=True)
    return render(request, "catalog/product_list.html", {"products": products})


def product_detail(request, id):
    product = get_object_or_404(Product, id=id, available=True)
    return render(request, "catalog/product_detail.html", {"product": product})


@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.add(product=product)
    return redirect("shop:cart_detail")


@require_POST
def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    return redirect("shop:cart_detail")


def cart_detail(request):
    cart = Cart(request)
    return render(request, "catalog/cart_detail.html", {"cart": cart})


def order_create(request):
    cart = Cart(request)
    if request.method == "POST":
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save()
            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item["product"],
                    price=item["price"],
                    quantity=item["quantity"],
                )
            cart.clear()
            return render(request, "catalog/order_created.html", {"order": order})
    else:
        form = OrderCreateForm()
    return render(request, "catalog/order_create.html", {"cart": cart, "form": form})
