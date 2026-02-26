from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Order, Payment, Vendor

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role']

class VendorSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = Vendor
        fields = '__all__'

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ['order']

class OrderSerializer(serializers.ModelSerializer):
    payment = PaymentSerializer(read_only=True)
    customer = UserSerializer(read_only=True)
    caterer_name = serializers.CharField(source='caterer.business_name', read_only=True)

    class Meta:
        model = Order
        fields = '__all__'
        read_only_fields = ['customer', 'total_price', 'created_at']

    def create(self, validated_data):
        # Auto-set the customer based on the request user
        request = self.context.get('request', None)
        if request and hasattr(request, 'user'):
            validated_data['customer'] = request.user
        return super().create(validated_data)
