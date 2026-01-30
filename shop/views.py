from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from .models import Product, Category, Cart, CartItem, Order, OrderItem, Notification
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.utils import timezone
from django.conf import settings
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .forms import RegisterForm, CheckoutForm, ProfileUpdateForm

from django.core.mail import send_mail, BadHeaderError
from .forms import ContactForm
from django.contrib.auth.forms import AuthenticationForm

def is_admin(user):
    return user.is_staff

# USER VIEWS

def product_list(request):
    q = request.GET.get('q', '')
    category = request.GET.get('category', '')
    products = Product.objects.all().order_by('-created_at')
    if q:
        products = products.filter(Q(name__icontains=q) | Q(sku__icontains=q))
    if category:
        products = products.filter(category__slug=category)
    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    products_page = paginator.get_page(page)
    categories = Category.objects.all()
    return render(request, 'user/product_list.html', {'products': products_page, 'categories': categories, 'q': q})

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'user/product_detail.html', {'product': product})

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful.')
            return redirect('shop:product_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RegisterForm()

    return render(request, 'user/register.html', {'form': form})




def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('shop:product_list')
    else:
        form = AuthenticationForm()
    return render(request, 'user/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('shop:product_list')

@login_required
def get_or_create_cart(user):
    cart, created = Cart.objects.get_or_create(user=user)
    return cart

# @login_required
# def cart_add(request, product_id):
#     product = get_object_or_404(Product, id=product_id)
#     cart = get_or_create_cart(request.user)
#     item, created = CartItem.objects.get_or_create(cart=cart, product=product)
#     if not created:
#         item.qty += 1
#         item.save()
#     return redirect('shop:cart')

# @login_required
# def cart_view(request):
#     cart = get_or_create_cart(request.user)
#     items = cart.items.select_related('product').all()
#     total = sum([item.total_price for item in items])
#     return render(request, 'user/cart.html', {'items': items, 'total': total})

# @login_required
# def cart_remove(request, item_id):
#     item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
#     item.delete()
#     return redirect('shop:cart')

@login_required(login_url='shop:login')
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    # Check if item already in cart
    cart_item, created = Cart.objects.get_or_create(user=request.user, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('shop:cart_view')


@login_required
def cart_view(request):
    cart_items = Cart.objects.filter(user=request.user)
    total_amount = sum(item.total_price for item in cart_items)
    return render(request, 'user/cart.html', {'cart_items': cart_items, 'total_amount': total_amount})


@login_required
def remove_from_cart(request, cart_id):
    cart_item = get_object_or_404(Cart, id=cart_id, user=request.user)
    cart_item.delete()
    return redirect('shop:cart_view')

@login_required
def update_cart_quantity(request, cart_id):
    if request.method == "POST":
        cart_item = get_object_or_404(Cart, id=cart_id, user=request.user)
        quantity = int(request.POST.get('quantity', 1))
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
        else:
            # Optional: delete if quantity is zero
            cart_item.delete()
    return redirect('shop:cart_view')

@login_required
def checkout_view(request):
    # Get all cart items for the logged-in user
    items = Cart.objects.filter(user=request.user).select_related('product')

    if not items.exists():
        messages.info(request, 'Your cart is empty.')
        return redirect('shop:product_list')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Create order
            order = form.save(commit=False)
            order.user = request.user
            order.total_amount = sum([item.product.discounted_price * item.quantity for item in items])
            order.save()

            # Create order items and reduce stock
            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    qty=item.quantity,
                    price=item.product.discounted_price
                )
                item.product.stock = max(0, item.product.stock - item.quantity)
                item.product.save()

            # Empty cart
            items.delete()

            messages.success(request, f'Order placed successfully! Order #{order.id}')
            return redirect('shop:product_list')
    else:
        # Pre-fill form with user data
        form = CheckoutForm(initial={
            'full_name': request.user.get_full_name() or request.user.username,
            'email': request.user.email,
            'mobile': request.user.mobile,
            'address': request.user.address,
            'pincode': request.user.pincode
        })

    total = sum([item.product.discounted_price * item.quantity for item in items])

    return render(request, 'user/checkout.html', {'form': form, 'items': items, 'total': total})
# @login_required
# def user_orders(request):
#     orders = request.user.orders.all().order_by('-placed_at')
#     return render(request, 'user/order_history.html', {'orders': orders})


# ADMIN custom views (protected by is_staff)

@user_passes_test(is_admin)
def admin_dashboard(request):
    # today's orders
    today = timezone.now().date()
    todays_orders = Order.objects.filter(placed_at__date=today)
    low_stock = Product.objects.filter(stock__lt=5)
    notifications = Notification.objects.order_by('-created_at')[:10]
    return render(request, 'admin/dashboard.html', {
        'todays_orders': todays_orders,
        'low_stock': low_stock,
        'notifications': notifications
    })

@user_passes_test(is_admin)
def admin_products(request):
    q = request.GET.get('q','')
    products = Product.objects.all().order_by('-created_at')
    if q:
        products = products.filter(Q(name__icontains=q) | Q(category__name__icontains=q))
    paginator = Paginator(products, 20)
    page = request.GET.get('page')
    products_page = paginator.get_page(page)
    return render(request, 'admin/products_list.html', {'products': products_page, 'q': q})

from .forms import RegisterForm  # reuse product addition via ModelForm would be better
from django import forms
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['category','name','sku','description','price','discount_percent','image','stock']

@user_passes_test(is_admin)
def admin_product_add(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product added.')
            return redirect('shop:admin_products')
    else:
        form = ProductForm()
    return render(request, 'admin/products_form.html', {'form': form, 'action': 'Add'})

@user_passes_test(is_admin)
def admin_product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated.')
            return redirect('shop:admin_products')
    else:
        form = ProductForm(instance=product)
    return render(request, 'admin/products_form.html', {'form': form, 'action': 'Edit'})

@user_passes_test(is_admin)
def admin_product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    messages.success(request, 'Product deleted.')
    return redirect('shop:admin_products')

@user_passes_test(is_admin)
def admin_orders(request):
    q = request.GET.get('q','')
    orders = Order.objects.all().order_by('-placed_at')
    if q:
        orders = orders.filter(Q(id__icontains=q) | Q(user__email__icontains=q) | Q(full_name__icontains=q))
    paginator = Paginator(orders, 20)
    page = request.GET.get('page')
    orders_page = paginator.get_page(page)
    return render(request, 'admin/orders_list.html', {'orders': orders_page, 'q': q})

@user_passes_test(is_admin)
def admin_update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Order._meta.get_field('status').choices).keys():
            order.status = new_status
            order.save()
            messages.success(request, f'Order {order.id} updated to {new_status}')
    return redirect('shop:admin_orders')

# @login_required
# def order_history(request):
#     # Fetch all orders of the logged-in user
#     orders = Order.objects.filter(user=request.user).order_by('-placed_at')
#     context = {
#         'orders': orders
#     }
#     return render(request, 'user/order_history.html', context)

@login_required
def order_history(request):
    orders_qs = Order.objects.filter(user=request.user).order_by("-placed_at")  # adjust field if needed

    page_size = 8   # change this number to show more/less orders per page
    paginator = Paginator(orders_qs, page_size)

    page = request.GET.get("page", 1)
    try:
        orders = paginator.page(page)
    except PageNotAnInteger:
        orders = paginator.page(1)
    except EmptyPage:
        orders = paginator.page(paginator.num_pages)

    return render(request, "user/order_history.html", {
        "orders": orders,       # this is a Page object now
        "paginator": paginator, # optionally useful in template
    })




@login_required
def profile_update(request):
    user = request.user

    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('shop:profile_update')
    else:
        form = ProfileUpdateForm(instance=user)

    return render(request, "user/profile_update.html", {"form": form})


def about(request):
    return render(request, 'user/about.html')





def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            subject = f"[Contact] {cd['subject']}"
            body = f"Name: {cd['name']}\nEmail: {cd['email']}\n\nMessage:\n{cd['message']}"
            recipient = getattr(settings, 'DEFAULT_FROM_EMAIL', None) or getattr(settings, 'ADMIN_EMAIL', None)

            try:
                if recipient:
                    send_mail(subject, body, cd['email'], [recipient], fail_silently=False)
                # else: no email configured — proceed without sending but still show success
                messages.success(request, "Thank you — your message has been sent. We'll contact you soon.")
            except BadHeaderError:
                messages.error(request, "Invalid header found.")
            except Exception as e:
                # Log error in production; for now show friendly message
                messages.error(request, "Sorry, something went wrong while sending your message. Please try again later.")
            return redirect('shop:contact')
    else:
        form = ContactForm()

    return render(request, 'user/contact.html', {'form': form})



def return_policy(request):
    return render(request, 'user/return_privacy_policy.html')



def services(request):
    return render(request, 'user/services.html')





import json
import os
from django.http import JsonResponse
from django.conf import settings

def chatbot_response(request):
    user_message = request.GET.get("message", "").lower()

    json_path = os.path.join(settings.BASE_DIR, "chatbot_data.json")

    with open(json_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    for item in data["questions"]:
        for keyword in item["keywords"]:
            if keyword in user_message:
                return JsonResponse({
                    "reply": item["answer"]
                })

    return JsonResponse({
        "reply": data["default_answer"]
    })








