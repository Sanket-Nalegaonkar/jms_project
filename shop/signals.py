from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import EmailMultiAlternatives, send_mail
from django.conf import settings
from .models import Product, Notification, Order



@receiver(post_save, sender=Order)
def order_status_change(sender, instance, created, **kwargs):
    if not created and instance.status == 'dispatched':

        subject = f'Your Order #{instance.id} is On the Way 🚚'
        from_email = settings.EMAIL_HOST_USER
        to_email = [instance.email]

        # Render HTML template
        html_content = f"""
        <div style="font-family: Arial, sans-serif; padding:20px; background:#f8f8f8;">
            <div style="background:#ffffff; padding:25px; border-radius:8px; max-width:600px; margin:auto;">

                <h2 style="color:#6f42c1; margin-bottom:10px;">Hello {instance.full_name},</h2>
                <p style="font-size:15px; color:#333;">
                    Great news! 🎉 Your order <strong>#{instance.id}</strong> has been 
                    <span style="color:green; font-weight:bold;">dispatched</span>.
                </p>

                <h3 style="color:#0d6efd; margin-top:25px;">📦 Order Summary</h3>
                <table style="width:100%; border-collapse:collapse; margin-top:10px;">
                    <tr>
                        <td style="padding:8px; border-bottom:1px solid #e6e6e6;"><strong>Order ID</strong></td>
                        <td style="padding:8px; border-bottom:1px solid #e6e6e6;">#{instance.id}</td>
                    </tr>
                    <tr>
                        <td style="padding:8px; border-bottom:1px solid #e6e6e6;"><strong>Name</strong></td>
                        <td style="padding:8px; border-bottom:1px solid #e6e6e6;">{instance.full_name}</td>
                    </tr>
                    <tr>
                        <td style="padding:8px; border-bottom:1px solid #e6e6e6;"><strong>Email</strong></td>
                        <td style="padding:8px; border-bottom:1px solid #e6e6e6;">{instance.email}</td>
                    </tr>
                    <tr>
                        <td style="padding:8px; border-bottom:1px solid #e6e6e6;"><strong>Total Amount</strong></td>
                        <td style="padding:8px; border-bottom:1px solid #e6e6e6;">₹{instance.total_amount}</td>
                    </tr>
                    <tr>
                        <td style="padding:8px;"><strong>Status</strong></td>
                        <td style="padding:8px; color:green; font-weight:bold;">Dispatched</td>
                    </tr>
                </table>

                <p style="margin-top:25px; font-size:14px; color:#555;">
                    Your package is now with our delivery partner and will reach you soon.
                    We will update you again once it is <strong>out for delivery</strong>.
                </p>

                <a href="#" 
                   style="display:inline-block; margin-top:20px; padding:10px 20px; background:#6f42c1; 
                          color:#fff; text-decoration:none; border-radius:6px; font-weight:600;">
                    Track My Order
                </a>

                <p style="margin-top:30px; font-size:13px; color:#888;">
                    Thank you for shopping with <strong>Jewellery Shop</strong>! ✨  
                    If you have any questions, feel free to contact us.
                </p>
            </div>
        </div>
        """

        # Plain-text fallback
        text_content = f"""
Hello {instance.full_name},

Your order #{instance.id} has been dispatched.

Order Summary:
Order ID: {instance.id}
Name: {instance.full_name}
Email: {instance.email}
Total Amount: ₹{instance.total_amount}
Status: Dispatched

Your package is now with our delivery partner and will reach you soon.
Thank you for shopping with Jewellery Shop!
        """

        email = EmailMultiAlternatives(subject, text_content, from_email, to_email)
        email.attach_alternative(html_content, "text/html")
        email.send(fail_silently=True)

        Notification.objects.create(message=f'Order #{instance.id} dispatched to {instance.email}')
