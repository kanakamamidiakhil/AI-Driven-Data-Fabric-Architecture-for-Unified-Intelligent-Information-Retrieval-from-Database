from django.db import models

class Customer(models.Model):
    unique_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    email = models.EmailField()
    phone_number = models.CharField(max_length=20)
    address = models.TextField()
    gender = models.CharField(max_length=10)

    class Meta:
        db_table = 'customers'
        managed = False  # Don't let Django manage this table

    def __str__(self):
        return self.name


class Product(models.Model):
    product_id = models.AutoField(primary_key=True)
    product_name = models.CharField(max_length=255)
    category = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_quantity = models.IntegerField()
    brand = models.CharField(max_length=100)

    class Meta:
        db_table = 'product'
        managed = False

    def __str__(self):
        return self.product_name


class Orders(models.Model):
    order_id = models.AutoField(primary_key=True)
    unique_id = models.ForeignKey(Customer, on_delete=models.DO_NOTHING, db_column='unique_id')
    orders_ordered = models.DateTimeField()
    category = models.CharField(max_length=100)
    quantity = models.IntegerField()
    money_paid = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'orders'
        managed = False

    def __str__(self):
        return f"Order {self.order_id}"


class Payment(models.Model):
    payment_id = models.AutoField(primary_key=True)
    order_id = models.ForeignKey(Orders, on_delete=models.DO_NOTHING, db_column='order_id')
    payment_method = models.CharField(max_length=50)
    payment_date = models.DateTimeField()
    payment_status = models.CharField(max_length=50)
    transaction_amount = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'payment'
        managed = False


class Delivery(models.Model):
    delivery_id = models.AutoField(primary_key=True)
    order_id = models.ForeignKey(Orders, on_delete=models.DO_NOTHING, db_column='order_id')
    shipping_address = models.TextField()
    shipping_date = models.DateTimeField()
    delivery_date = models.DateTimeField(null=True, blank=True)
    delivery_status = models.CharField(max_length=50)
    carrier = models.CharField(max_length=100)

    class Meta:
        db_table = 'delivery'
        managed = False


class Review(models.Model):
    review_id = models.AutoField(primary_key=True)
    customer_id = models.ForeignKey(Customer, on_delete=models.DO_NOTHING, db_column='customer_id', related_name='reviews')
    product_id = models.ForeignKey(Product, on_delete=models.DO_NOTHING, db_column='product_id')
    rating = models.IntegerField()
    review_text = models.TextField()
    review_date = models.DateTimeField()

    class Meta:
        db_table = 'review'
        managed = False


class CustomerActivity(models.Model):
    activity_id = models.AutoField(primary_key=True)
    customer_id = models.ForeignKey(Customer, on_delete=models.DO_NOTHING, db_column='customer_id', related_name='activities')
    activity_type = models.CharField(max_length=100)
    activity_timestamp = models.DateTimeField()
    page_visited = models.CharField(max_length=255)
    session_duration = models.IntegerField()

    class Meta:
        db_table = 'customer_activity'
        managed = False


class Supplier(models.Model):
    supplier_id = models.AutoField(primary_key=True)
    supplier_name = models.CharField(max_length=255)
    contact_email = models.EmailField()
    phone_number = models.CharField(max_length=20)
    address = models.TextField()

    class Meta:
        db_table = 'supplier'
        managed = False

    def __str__(self):
        return self.supplier_name


class Inventory(models.Model):
    inventory_id = models.AutoField(primary_key=True)
    product_id = models.ForeignKey(Product, on_delete=models.DO_NOTHING, db_column='product_id')
    supplier_id = models.ForeignKey(Supplier, on_delete=models.DO_NOTHING, db_column='supplier_id')
    quantity_available = models.IntegerField()
    last_updated = models.DateTimeField()

    class Meta:
        db_table = 'inventory'
        managed = False