import uuid
from django.db import migrations, models
import django.db.models.deletion
class Migration(migrations.Migration):
    dependencies=[('booking','0001_initial')]
    operations=[
      migrations.CreateModel(name='GiftTariff',fields=[('id',models.BigAutoField(primary_key=True,serialize=False,auto_created=True,verbose_name='ID'))]+[(f'price{i}',models.PositiveIntegerField(default=v)) for i,v in enumerate([1500000,2600000,3600000,4400000],1)]),
      migrations.CreateModel(name='Request',fields=[('id',models.BigAutoField(primary_key=True,serialize=False,auto_created=True,verbose_name='ID')),('token',models.UUIDField(default=uuid.uuid4,unique=True,editable=False)),('kind',models.CharField(max_length=8,choices=[('date','Tour'),('gift','Gift'),('redeem','Redeem')])),('date',models.DateField(null=True,blank=True)),('riders',models.PositiveSmallIntegerField()),('levels',models.JSONField(default=list,blank=True)),('price',models.PositiveIntegerField()),('name',models.CharField(max_length=120)),('contact',models.CharField(max_length=120)),('status',models.CharField(max_length=12,choices=[('new','New'),('confirmed','Confirmed'),('cancelled','Cancelled')],default='new')),('deposit',models.PositiveIntegerField(default=0)),('created',models.DateTimeField(auto_now_add=True))]),
      migrations.CreateModel(name='Voucher',fields=[('id',models.BigAutoField(primary_key=True,serialize=False,auto_created=True,verbose_name='ID')),('token',models.UUIDField(default=uuid.uuid4,unique=True,editable=False)),('active',models.BooleanField(default=True)),('used',models.BooleanField(default=False)),('purchase',models.OneToOneField(on_delete=django.db.models.deletion.PROTECT,related_name='issued_voucher',to='booking.request'))]),
      migrations.AddField(model_name='request',name='voucher',field=models.ForeignKey(null=True,blank=True,on_delete=django.db.models.deletion.PROTECT,related_name='requests',to='booking.voucher'))]
