from django.db import models
class Day(models.Model):
    date=models.DateField(unique=True)
    available=models.BooleanField(default=True)
    price1=models.PositiveIntegerField(default=1500000)
    price2=models.PositiveIntegerField(default=2600000)
    price3=models.PositiveIntegerField(default=3600000)
    price4=models.PositiveIntegerField(default=4400000)
    class Meta:
        ordering=['date']
        verbose_name='Дата выезда'
        verbose_name_plural='Даты выездов'
    def __str__(self): return str(self.date)

import uuid
class GiftTariff(models.Model):
    price1=models.PositiveIntegerField(default=1500000)
    price2=models.PositiveIntegerField(default=2600000)
    price3=models.PositiveIntegerField(default=3600000)
    price4=models.PositiveIntegerField(default=4400000)
    def __str__(self): return 'Gift tariffs'

class Request(models.Model):
    token=models.UUIDField(default=uuid.uuid4,unique=True,editable=False)
    kind=models.CharField(max_length=8,choices=[('date','Tour'),('gift','Gift'),('redeem','Redeem')])
    date=models.DateField(null=True,blank=True)
    riders=models.PositiveSmallIntegerField()
    levels=models.JSONField(default=list,blank=True)
    price=models.PositiveIntegerField()
    name=models.CharField(max_length=120)
    recipient_name=models.CharField(max_length=120,blank=True,default="")
    contact=models.CharField(max_length=120)
    status=models.CharField(max_length=12,choices=[('new','New'),('confirmed','Confirmed'),('cancelled','Cancelled')],default='new')
    deposit=models.PositiveIntegerField(default=0)
    voucher=models.ForeignKey('Voucher',null=True,blank=True,on_delete=models.PROTECT,related_name='requests')
    created=models.DateTimeField(auto_now_add=True)
    def __str__(self): return f'{self.kind} #{self.pk}'

class Voucher(models.Model):
    token=models.UUIDField(default=uuid.uuid4,unique=True,editable=False)
    purchase=models.OneToOneField(Request,on_delete=models.PROTECT,related_name='issued_voucher')
    active=models.BooleanField(default=True)
    used=models.BooleanField(default=False)
    def __str__(self): return str(self.token)

class TelegramDetails(models.Model):
    request=models.OneToOneField(Request,on_delete=models.CASCADE,related_name="telegram_details")
    chat_id=models.BigIntegerField()
    participants=models.JSONField(default=list)
    notified=models.BooleanField(default=False)

class TelegramDraft(models.Model):
    chat_id=models.BigIntegerField(unique=True)
    data=models.JSONField(default=dict)
