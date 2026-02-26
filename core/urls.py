from django.urls import path
from . import views

urlpatterns = [
    # Template Views
    path('', views.landing_page, name='landing'),
    path('login/', views.login_view, name='login'),
    path('admin-login/', views.admin_login, name='admin_login'),
    path('customer-register/', views.customer_register, name='customer_register'),
    path('vendor-register/', views.vendor_register, name='vendor_register'),
    path('logout/', views.logout_view, name='logout'),
    path('customer/', views.customer_dashboard, name='customer_dashboard'),
    path('vendor/', views.vendor_dashboard, name='vendor_dashboard'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    # DRF APIs
    path('api/customer/orders/', views.CustomerOrderListCreateAPIView.as_view(), name='api_customer_orders'),
    path('api/vendor/orders/', views.VendorOrderListAPIView.as_view(), name='api_vendor_orders'),
    path('api/vendor/orders/<int:pk>/', views.VendorOrderUpdateAPIView.as_view(), name='api_vendor_order_update'),
    path('api/admin/orders/', views.AdminOrderListAPIView.as_view(), name='api_admin_orders'),
    path('api/admin/payments/', views.AdminPaymentListAPIView.as_view(), name='api_admin_payments'),
]