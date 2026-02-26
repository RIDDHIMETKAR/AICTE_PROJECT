from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Order, Payment, Vendor, User
from .serializers import OrderSerializer, PaymentSerializer
from .permissions import IsAdminRole, IsVendorRole, IsCustomerRole
from .forms import OrderForm

# ======================== DRF API VIEWS ========================

class CustomerOrderListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsCustomerRole]

    def get_queryset(self):
        return Order.objects.filter(customer=self.request.user)

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)

class VendorOrderListAPIView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsVendorRole]

    def get_queryset(self):
        return Order.objects.filter(caterer__user=self.request.user)

class VendorOrderUpdateAPIView(generics.UpdateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsVendorRole]

    def get_queryset(self):
        return Order.objects.filter(caterer__user=self.request.user)

class AdminOrderListAPIView(generics.ListAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsAdminRole]

class AdminPaymentListAPIView(generics.ListAPIView):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated, IsAdminRole]

# ======================== DJANGO TEMPLATE VIEWS ========================

def landing_page(request):
    return render(request, 'core/landing.html')

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            if user.role == 'Admin':
                 return redirect('admin_dashboard')
            elif user.role == 'Vendor':
                 return redirect('vendor_dashboard')
            else:
                 return redirect('customer_dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'core/login.html', {'form': form, 'title': 'Login/Customer'})

def admin_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, Admin {user.username}!")
            return redirect('admin_dashboard')
        else:
            messages.error(request, "Invalid administrator credentials.")
    else:
        form = AuthenticationForm()
    return render(request, 'core/login.html', {'form': form, 'title': 'Admin Portal', 'is_admin': True})

def vendor_register(request):
    from .forms import VendorRegistrationForm
    if request.method == 'POST':
        form = VendorRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'Vendor'
            user.save()
            Vendor.objects.create(
                user=user,
                name=form.cleaned_data.get('name'),
                business_name=form.cleaned_data.get('business_name'),
                contact_number=form.cleaned_data.get('contact_number'),
                address=form.cleaned_data.get('address'),
                city=form.cleaned_data.get('city'),
                price_per_plate=form.cleaned_data.get('price_per_plate')
            )
            login(request, user)
            messages.success(request, "Vendor account created successfully!")
            return redirect('vendor_dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = VendorRegistrationForm()
    return render(request, 'core/vendor_register.html', {'form': form})

def customer_register(request):
    from .forms import CustomerRegistrationForm
    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'Customer'
            user.save()
            login(request, user)
            messages.success(request, "Customer account created successfully!")
            return redirect('customer_dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomerRegistrationForm()
    return render(request, 'core/customer_register.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')

@login_required
def customer_dashboard(request):
    if request.user.role != 'Customer':
        return redirect('login')
    
    orders = Order.objects.filter(customer=request.user).order_by('-created_at')
    
    status_filter = request.GET.get('status')
    if status_filter:
        orders = orders.filter(status=status_filter)

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            new_order = form.save(commit=False)
            new_order.customer = request.user
            new_order.save()
            messages.success(request, "Your order has been placed successfully!")
            return redirect('customer_dashboard')
        else:
            messages.error(request, "Failed to place order. Check the inputs.")
    else:
        form = OrderForm()
        
    return render(request, 'core/customer_dashboard.html', {'orders': orders, 'form': form})

@login_required
def vendor_dashboard(request):
    if request.user.role != 'Vendor':
        return redirect('login')
    
    vendor = get_object_or_404(Vendor, user=request.user)
    orders = Order.objects.filter(caterer=vendor).order_by('-created_at')
    
    status_filter = request.GET.get('status')
    if status_filter:
        orders = orders.filter(status=status_filter)

    payments = Payment.objects.filter(order__in=orders)
    
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        new_status = request.POST.get('status')
        order = get_object_or_404(Order, id=order_id, caterer=vendor)
        order.status = new_status
        order.save()
        messages.success(request, f"Order #{order.id} status updated to {new_status}!")
        return redirect('vendor_dashboard')
        
    return render(request, 'core/vendor_dashboard.html', {'orders': orders, 'payments': payments, 'vendor': vendor})

@login_required
def admin_dashboard(request):
    if request.user.role != 'Admin':
        return redirect('login')
        
    orders = Order.objects.all().order_by('-created_at')
    vendors = Vendor.objects.all()
    payments = Payment.objects.all()
    
    return render(request, 'core/admin_dashboard.html', {'orders': orders, 'vendors': vendors, 'payments': payments})