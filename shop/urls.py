from django.urls import path
from . import views

app_name = 'shop'

urlpatterns = [
    # User views
    path('', views.product_list, name='product_list'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    # path('cart/', views.cart_view, name='cart'),
    # path('cart/add/<int:product_id>/', views.cart_add, name='cart_add'),
    # path('cart/remove/<int:item_id>/', views.cart_remove, name='cart_remove'),

    path('cart/', views.cart_view, name='cart_view'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:cart_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:cart_id>/', views.update_cart_quantity, name='update_cart_quantity'),
    path('checkout/', views.checkout_view, name='checkout'),
    # path('orders/', views.user_orders, name='user_orders'),
    path('orders/', views.order_history, name='order_history'),
    path('policy/', views.return_policy, name='return_policy'),


    path('profile/update/', views.profile_update, name='profile_update'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path("chatbot/", views.chatbot_response, name="chatbot"),
    path('services/', views.services, name='services'),




    # Admin/custom admin pages
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/products/', views.admin_products, name='admin_products'),
    path('admin/product/add/', views.admin_product_add, name='admin_product_add'),
    path('admin/product/edit/<int:pk>/', views.admin_product_edit, name='admin_product_edit'),
    path('admin/product/delete/<int:pk>/', views.admin_product_delete, name='admin_product_delete'),
    path('admin/orders/', views.admin_orders, name='admin_orders'),
    path('admin/order/update-status/<int:order_id>/', views.admin_update_order_status, name='admin_update_order_status'),
]
