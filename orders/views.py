from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import MenuItem, Order, OrderItem
from .forms import CartAddForm, CheckoutForm

def menu(request):
    items = MenuItem.objects.all()
    return render(request, 'orders/menu.html', {'items': items})

@login_required
def add_to_cart(request, item_id):
    item = get_object_or_404(MenuItem, pk=item_id)
    form = CartAddForm(request.POST)
    if form.is_valid():
        cart = request.session.get('cart', {})
        cart[str(item_id)] = cart.get(str(item_id), 0) + form.cleaned_data['quantity']
        request.session['cart'] = cart
    return redirect('cart')

def cart(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0
    for item_id, qty in cart.items():
        menu_item = MenuItem.objects.get(pk=item_id)
        subtotal = menu_item.price * qty
        items.append({'item': menu_item, 'quantity': qty, 'subtotal': subtotal})
        total += subtotal
    return render(request, 'orders/cart.html', {'cart_items': items, 'total': total})

@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('menu')
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(user=request.user, total=0)
            total = 0
            for item_id, qty in cart.items():
                menu_item = MenuItem.objects.get(pk=item_id)
                subtotal = menu_item.price * qty
                OrderItem.objects.create(order=order, menu_item=menu_item, quantity=qty, subtotal=subtotal)
                total += subtotal
            order.total = total
            order.save()
            request.session['cart'] = {}
            return redirect('order_history')
    else:
        form = CheckoutForm()
    return render(request, 'orders/checkout.html', {'form': form})

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'orders/order_history.html', {'orders': orders})

@login_required
def admin_dashboard(request):
    all_orders = Order.objects.all()
    return render(request, 'orders/admin_dashboard.html', {'all_orders': all_orders})
