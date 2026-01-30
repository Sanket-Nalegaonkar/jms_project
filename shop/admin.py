from django.contrib import admin
from .models import CustomUser, Category, Product, Cart, CartItem, Order, OrderItem, Notification
from django.utils.html import format_html

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username','email','mobile','is_staff')
    search_fields = ('username','email','mobile')

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name','slug')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name','category','sku','stock','price','discount_percent','discounted_price_preview')
    list_filter = ('category',)
    search_fields = ('name','sku')
    readonly_fields = ('created_at',)
    fields = ('category','name','sku','description','price','discount_percent','image','hover_image','stock','created_at')

    def discounted_price_preview(self, obj):
        return obj.discounted_price
    discounted_price_preview.short_description = 'Discount Price'

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id','user','status','placed_at','total_amount','address','pincode','mobile','email')
    list_filter = ('status','placed_at')
    search_fields = ('id','user__email','user__username','full_name')
    list_editable = ('status',)

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'qty', 'price')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('message','created_at','read')
    list_filter = ('read',)

# Register the rest
admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(OrderItem)



