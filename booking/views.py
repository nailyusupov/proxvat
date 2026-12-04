import os
from django.shortcuts import render
from django.http import Http404,HttpResponse
from django.utils.timezone import localdate
from .models import Day
COPY={
'ru':['Эндуро-туры в Ташкенте и Узбекистане','Туда, где заканчивается асфальт.','Однодневные эндуро-приключения в горах Узбекистана. Мы предоставляем всё необходимое. Открой для себя горы с совершенно другой стороны.','Выбрать дату прохвата','Всё уже включено','Мотоцикл|Экипировка|Трансфер из Ташкента|Гид|Базовое обучение','Участники','Стоимость всей группы','Демонстрация: заявки пока не принимаются.','Свободные даты','Нет доступных дат','Пн|Вт|Ср|Чт|Пт|Сб|Вс'],
'en':['Enduro tours in Tashkent and Uzbekistan','Where the asphalt ends.','One-day enduro adventures in the mountains of Uzbekistan. We provide everything you need. Discover the mountains from a new perspective.','Choose your adventure date','Everything is included','Motorcycle|Protective gear|Transfer from Tashkent|Guide|Basic training','Riders','Total group price','Demo: booking requests are not yet accepted.','Available dates','No available dates','Mon|Tue|Wed|Thu|Fri|Sat|Sun'],
'uz':['Toshkent va O‘zbekistonda enduro turlari','Asfalt tugagan joyda.','O‘zbekiston tog‘larida bir kunlik enduro sarguzashtlari. Barcha zarur jihozlarni taqdim etamiz. Tog‘larni yangicha kashf eting.','Sayohat sanasini tanlang','Barchasi kiritilgan','Mototsikl|Himoya jihozlari|Toshkentdan transfer|Gid|Boshlang‘ich ta’lim','Ishtirokchilar','Guruh uchun umumiy narx','Demo: arizalar hozircha qabul qilinmaydi.','Bo‘sh sanalar','Bo‘sh sanalar yo‘q','Du|Se|Ch|Pa|Ju|Sh|Ya']}
def robots(request):
    import os
    rules = 'User-agent: *\nDisallow: /\n'
    if os.getenv('ENABLE_INDEXING') == '1':
        rules = 'User-agent: *\nDisallow: /admin/\nDisallow: /*/success/\nDisallow: /*/voucher/\nSitemap: https://proxvat.uz/sitemap.xml\n'
    return HttpResponse(rules, content_type='text/plain')
def sitemap(request): return HttpResponse('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>https://proxvat.uz/{l}/</loc></url>' for l in COPY)+'</urlset>',content_type='application/xml')

from .content import CONTENT, KEYS
from .communication import labels
from .models import GiftTariff, Request, Voucher
from django.db import transaction
from django.shortcuts import redirect
from datetime import date
from django.core.exceptions import ValidationError

def home(request,lang):
    if lang not in COPY: raise Http404
    t=COPY[lang]; c=dict(zip(KEYS,CONTENT[lang])); today=localdate()
    tariff,_=GiftTariff.objects.get_or_create(pk=1)
    prices=[tariff.price1,tariff.price2,tariff.price3,tariff.price4]
    voucher=None; error=False
    code=request.POST.get('voucher') if request.method=='POST' else request.GET.get('voucher')
    if code and request.method=='GET':
        from uuid import UUID
        try: return redirect('voucher_page',lang=lang,token=UUID(code))
        except ValueError: raise Http404
    if code:
        try: voucher=Voucher.objects.select_related('purchase').get(token=code,active=True,used=False)
        except (Voucher.DoesNotExist,ValidationError,ValueError): return HttpResponse(c['invalid'],status=400)
    if request.method=='POST':
        try:
            with transaction.atomic():
                kind='redeem' if voucher else request.POST.get('kind')
                if kind not in ('date','gift','redeem') or (kind=='redeem' and not voucher): raise ValueError()
                n=int(request.POST.get('riders','0')); levels=request.POST.getlist('levels')
                if not 1<=n<=4: raise ValueError()
                name=request.POST.get('name','').strip(); contact=request.POST.get('contact','').strip()
                if not name or not contact or len(name)>120 or len(contact)>120: raise ValueError()
                chosen=None
                if kind!='gift':
                    if len(levels)!=n or any(x not in ('new','beginner','confident') for x in levels): raise ValueError()
                    chosen=date.fromisoformat(request.POST.get('date',''))
                    day=Day.objects.select_for_update().get(date=chosen,available=True)
                    if chosen<today or Request.objects.filter(date=chosen,status='confirmed').exists(): raise ValueError()
                    price=getattr(day,f'price{n}')
                else: price=prices[n-1]; levels=[]
                if voucher:
                    voucher=Voucher.objects.select_for_update().get(pk=voucher.pk,active=True,used=False)
                    if n!=voucher.purchase.riders or voucher.requests.filter(status__in=['new','confirmed']).exists(): raise ValueError()
                    price=voucher.purchase.price
                recipient=request.POST.get('recipient_name','').strip() if kind=='gift' else ''
                if len(recipient)>120: raise ValueError()
                obj=Request.objects.create(recipient_name=recipient,kind=kind,date=chosen,riders=n,levels=levels,price=price,name=name,contact=contact,voucher=voucher)
            request.session['last_booking']=str(obj.token)
            request.session['analytics_lead_pending']=True
            return redirect('booking_success_clean',lang=lang)
        except (ValueError,Day.DoesNotExist,Voucher.DoesNotExist): error=True
    booked=Request.objects.filter(status='confirmed',date__isnull=False).values_list('date',flat=True)
    days=[{'date':d.date.isoformat(),'prices':[d.price1,d.price2,d.price3,d.price4]} for d in Day.objects.filter(available=True,date__gte=today).exclude(date__in=booked)]
    gear=list(zip('helmet balaclava armor jersey pants knees gloves boots'.split(),c['gear_items'].split('|')))
    return render(request,'home.html',dict(indexing=os.getenv('ENABLE_INDEXING') == '1', analytics_enabled=os.getenv('ENABLE_ANALYTICS') == '1' and not code, msg=labels(lang),recipient_label={'ru':'Имя получателя подарка (необязательно)','en':'Gift recipient name (optional)','uz':'Sovg‘a oluvchining ismi (ixtiyoriy)'}[lang],c=c,gear=gear,lang=lang,title=t[0],headline=t[1],description=t[2]+' '+c['novice'],cta=t[3],included=t[4],services=t[5].split('|'),riders=t[6],total=t[7],dates=t[9],empty=t[10],weekdays=t[11].split('|'),days=days,today=today.isoformat(),gift_prices=prices,voucher=voucher,voucher_price=voucher.purchase.price if voucher else None,voucher_riders=voucher.purchase.riders if voucher else None,error=error,submitted=request.GET.get('submitted')=='1'))
