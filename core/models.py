from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ('Customer', 'Customer'),
        ('Vendor', 'Vendor'),
        ('Admin', 'Admin'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='Customer')

class Vendor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, limit_choices_to={'role': 'Vendor'})
    name = models.CharField(max_length=150)
    business_name = models.CharField(max_length=200)
    contact_number = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100)
    price_per_plate = models.DecimalField(max_digits=10, decimal_places=2)
    rating = models.FloatField(default=0)
    description = models.TextField()
    image = models.ImageField(upload_to='vendors/', blank=True, null=True)

    def __str__(self):
        return f"{self.business_name} ({self.name})"

class Order(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Confirmed', 'Confirmed'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    )
    
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders_placed')
    caterer = models.ForeignKey(Vendor, on_delete=models.CASCADE, related_name='orders_received')
    event_date = models.DateField()
    event_location = models.CharField(max_length=255)
    number_of_guests = models.IntegerField()
    total_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.total_price and self.caterer and self.number_of_guests:
            self.total_price = self.number_of_guests * self.caterer.price_per_plate
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order #{self.id} - {self.customer.username} - {self.caterer.business_name}"

class Payment(models.Model):
    PAYMENT_METHOD_CHOICES = (
        ('UPI', 'UPI'),
        ('Card', 'Card'),
        ('Cash', 'Cash'),
    )
    PAYMENT_STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Successful', 'Successful'),
        ('Failed', 'Failed'),
    )

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='Cash')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='Pending')
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    payment_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment for Order #{self.order.id} - {self.payment_status}"

from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=Order)
def create_payment_for_order(sender, instance, created, **kwargs):
    if created:
        Payment.objects.create(order=instance)