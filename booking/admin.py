from django.contrib import admin
from .models import Day
@admin.register(Day)
class DayAdmin(admin.ModelAdmin):
    list_display=('date','available','price1','price2','price3','price4')
    list_editable=('available','price1','price2','price3','price4')
    list_filter=('available',)
    date_hierarchy='date'
admin.site.site_header='PROXVAT.UZ — Управление'

from .models import GiftTariff, Request, Voucher
from django.db import transaction
from django.contrib import messages
from django.http import HttpResponse
from django.urls import path, reverse
from django.utils.html import format_html
import io
import qrcode
@admin.register(GiftTariff)
class GiftTariffAdmin(admin.ModelAdmin):
    def has_add_permission(self,request): return not GiftTariff.objects.exists()
    def has_delete_permission(self,request,obj=None): return False
@admin.register(Request)
class RequestAdmin(admin.ModelAdmin):
    list_display=('id','kind','date','riders','price','status','deposit','created')
    list_filter=('kind','status')
    readonly_fields=('kind','date','riders','levels','price','name','recipient_name','contact','status','voucher','created','token')
    actions=['confirm','cancel','issue']
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False
    @admin.action(description='Confirm selected tour requests')
    def confirm(self,request,queryset):
        for pk in queryset.values_list('pk',flat=True):
            with transaction.atomic():
                obj=Request.objects.select_for_update().get(pk=pk)
                if obj.kind=='gift' or obj.status!='new': continue
                day=Day.objects.select_for_update().filter(date=obj.date,available=True).first()
                if not day or Request.objects.filter(date=obj.date,status='confirmed').exists():
                    self.message_user(request,f'#{pk}: date unavailable',messages.ERROR); continue
                if obj.voucher_id:
                    v=Voucher.objects.select_for_update().get(pk=obj.voucher_id)
                    if v.used or not v.active: continue
                    v.used=True; v.save(update_fields=['used'])
                obj.status='confirmed'; obj.save(update_fields=['status'])
    @admin.action(description='Cancel selected pending requests')
    def cancel(self,request,queryset): queryset.filter(status='new').update(status='cancelled')
    @admin.action(description='Issue voucher after recording deposit')
    def issue(self,request,queryset):
        for pk in queryset.values_list('pk',flat=True):
            with transaction.atomic():
                obj=Request.objects.select_for_update().get(pk=pk)
                if obj.kind!='gift' or obj.status=='cancelled' or not 0<obj.deposit<=obj.price:
                    self.message_user(request,f'#{pk}: valid deposit required',messages.ERROR); continue
                Voucher.objects.get_or_create(purchase=obj); obj.status='confirmed'; obj.save(update_fields=['status'])
@admin.register(Voucher)
class VoucherAdmin(admin.ModelAdmin):
    list_display=('token','purchase','active','used','qr_link')
    readonly_fields=('token','purchase','used','qr_link')
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False
    def get_urls(self): return [path('<int:pk>/qr/',self.admin_site.admin_view(self.qr),name='voucher_qr')]+super().get_urls()
    def qr_link(self,obj):
        if obj.pk: return format_html('<a href="{}">QR PNG</a>',reverse('admin:voucher_qr',args=[obj.pk]))
    def qr(self,request,pk):
        from django.shortcuts import get_object_or_404
        from django.core.exceptions import PermissionDenied
        if not self.has_view_permission(request): raise PermissionDenied
        v=get_object_or_404(Voucher,pk=pk)
        import os
        route=reverse('voucher_page',kwargs={'lang':'ru','token':v.token})
        base=os.environ.get('PUBLIC_BASE_URL','').rstrip('/')
        url=base+route if base else request.build_absolute_uri(route)
        out=io.BytesIO(); qrcode.make(url).save(out,format='PNG')
        return HttpResponse(out.getvalue(),content_type='image/png')

from .models import TelegramDetails
@admin.register(TelegramDetails)
class TelegramDetailsAdmin(admin.ModelAdmin):
    list_display=("request","chat_id","notified")
    readonly_fields=("request","chat_id","participants","notified")
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False
