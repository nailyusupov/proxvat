from django.shortcuts import render, get_object_or_404
from django.http import Http404
from django.views.decorators.cache import never_cache
from .models import Request, Voucher

COPY = {
'ru': ['Заявка успешно принята!', 'Наш менеджер свяжется с тобой по контактным данным, указанным при бронировании, чтобы уточнить детали и согласовать оплату. Бронирование ожидает подтверждения.', 'Тебе подарили приключение!', 'Горы ждут тебя!', 'Тебя ожидает незабываемое эндуро-приключение в горах Узбекистана. Даже если ты никогда не ездил на мотоцикле, мы поможем освоить управление и подобрать маршрут.', 'Для уточнения деталей или выбора даты поездки свяжись с нашим менеджером в Telegram.', 'Связаться с менеджером', 'Забронировать через Telegram-бот', 'Подписаться на нас в Instagram', 'На главную', 'Номер', 'Участники', 'Дата', 'На твой выбор', 'Стоимость', 'Ваучер уже использован или недоступен. Свяжись с менеджером для уточнения.', 'До встречи в горах!', 'Мотоцикл 300 см³, полный комплект экипировки, трансфер, гид и базовое обучение включены.', 'Есть вопросы?', 'Подарочный ваучер', 'Привет'],
'en': ['Request received!', 'Our manager will contact you using the details provided when booking to discuss the trip and payment. Your booking is awaiting confirmation.', 'An adventure just for you!', 'The mountains are waiting!', 'An unforgettable enduro adventure in the mountains of Uzbekistan awaits. Even if you have never ridden before, we will help you learn and choose a suitable route.', 'Contact our manager on Telegram to discuss the details or choose your trip date.', 'Contact our manager', 'Book via Telegram bot', 'Follow us on Instagram', 'Back to homepage', 'Reference', 'Riders', 'Date', 'Your choice', 'Total price', 'This voucher has been used or is unavailable. Contact our manager for details.', 'See you in the mountains!', 'A 300 cc motorcycle, full protective gear, transfer, guide and basic training are included.', 'Any questions?', 'Gift voucher', 'Hello'],
'uz': ['Arizangiz qabul qilindi!', 'Menejerimiz sayohat tafsilotlari va to‘lovni kelishish uchun bron qilishda ko‘rsatgan aloqa ma’lumotlaringiz orqali siz bilan bog‘lanadi. Bron tasdiqlanishi kutilmoqda.', 'Sizga sarguzasht sovg‘a qilishdi!', 'Tog‘lar sizni kutmoqda!', 'Sizni O‘zbekiston tog‘larida unutilmas enduro sarguzashti kutmoqda. Mototsikl haydamagan bo‘lsangiz ham, boshqarishni o‘rganishga va mos yo‘nalish tanlashga yordam beramiz.', 'Tafsilotlarni aniqlash yoki sayohat sanasini tanlash uchun Telegram orqali menejerimiz bilan bog‘laning.', 'Menejer bilan bog‘lanish', 'Telegram bot orqali bron qilish', 'Instagram sahifamizga obuna bo‘ling', 'Bosh sahifaga', 'Raqam', 'Ishtirokchilar', 'Sana', 'O‘zingiz tanlaysiz', 'Umumiy narx', 'Vaucher ishlatilgan yoki faol emas. Tafsilotlar uchun menejer bilan bog‘laning.', 'Tog‘larda ko‘rishguncha!', '300 sm³ mototsikl, to‘liq himoya jihozlari, transfer, gid va boshlang‘ich ta’lim kiritilgan.', 'Savollaringiz bormi?', 'Sovg‘a vaucheri', 'Salom']}
KEYS='success success_text gift_head mountains adventure choose manager bot instagram home reference riders date open_date price unavailable farewell included questions gift hello'.split()
def labels(lang):
    if lang not in COPY: raise Http404
    return dict(zip(KEYS,COPY[lang]))
@never_cache
def success(request,lang,token):
    c=labels(lang)
    obj=get_object_or_404(Request,token=token)
    if request.session.get('last_booking')!=str(token): raise Http404
    return render(request,'communication.html',{'lang':lang,'msg':c,'obj':obj,'heading':c['success']})
@never_cache
def voucher_page(request,lang,token):
    c=labels(lang)
    v=get_object_or_404(Voucher.objects.select_related('purchase'),token=token)
    return render(request,'communication.html',{'lang':lang,'msg':c,'obj':v.purchase,'voucher_page':True,'unavailable':not v.active or v.used,'heading':c['gift_head'],'recipient':v.purchase.recipient_name})

@never_cache
def success_clean(request,lang):
    import os
    c=labels(lang)
    token=request.session.get('last_booking')
    if not token: raise Http404
    obj=get_object_or_404(Request,token=token)
    pending=request.session.pop('analytics_lead_pending',False)
    return render(request,'communication.html',{'lang':lang,'msg':c,'obj':obj,'heading':c['success'],'analytics_enabled':os.getenv('ENABLE_ANALYTICS') == '1','analytics_lead':pending,'analytics_kind':obj.kind})
