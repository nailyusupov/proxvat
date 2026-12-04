import asyncio, os, uuid, logging
from datetime import date
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.timezone import localdate
from asgiref.sync import sync_to_async
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command as TelegramCommand
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from booking.models import Day, Request, Voucher, GiftTariff, TelegramDetails, TelegramDraft
log=logging.getLogger(__name__)
LEVELS=['Новичок','Начинающий','Уверенный']; KEYS=['new','beginner','confident']
QUESTIONS=[('name','Имя участника',None),('gender','Пол',['Мужской','Женский','Не указывать']),('age','Возраст',None),('height','Рост, см',None),('weight','Вес, кг',None),('shoe','Размер обуви EU',None),('level','Уровень подготовки',LEVELS),('route','Пожелания по маршруту',['Живописный','Умеренно сложный','На усмотрение гида']),('notes','Дополнительные пожелания',['Нет'])]
MENU=['Забронировать прохват','Подарочный ваучер','Активировать ваучер','Что включено','Менеджер']
def kb(items): return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=x)] for x in items],resize_keyboard=True) if items else ReplyKeyboardRemove()
@sync_to_async
def load(chat): return TelegramDraft.objects.get_or_create(chat_id=chat)[0].data
@sync_to_async
def save(chat,d): TelegramDraft.objects.update_or_create(chat_id=chat,defaults={'data':d})
@sync_to_async
def dates(): return list(Day.objects.filter(available=True,date__gte=localdate()).exclude(date__in=Request.objects.filter(status='confirmed',date__isnull=False).values('date')).values_list('date',flat=True)[:24])
@sync_to_async
def lookup(token):
    v=Voucher.objects.select_related('purchase').filter(token=token,active=True,used=False).first()
    return {'riders':v.purchase.riders,'price':v.purchase.price} if v else None
@sync_to_async
def quote(d):
    n=d['riders']
    if d['kind']=='redeem': return Voucher.objects.get(token=d['voucher'],active=True,used=False).purchase.price
    obj=GiftTariff.objects.get_or_create(pk=1)[0] if d['kind']=='gift' else Day.objects.get(date=d['date'],available=True)
    return getattr(obj,f'price{n}')
@sync_to_async
def submit(chat,d):
    with transaction.atomic():
        draft=TelegramDraft.objects.select_for_update().get(chat_id=chat)
        if draft.data.get('stage')!='confirm': raise ValueError('Already submitted')
        n=d['riders']; kind=d['kind']; chosen=None; v=None
        if kind!='gift':
            chosen=date.fromisoformat(d['date']); day=Day.objects.select_for_update().get(date=chosen,available=True)
            if chosen<localdate() or Request.objects.filter(date=chosen,status='confirmed').exists(): raise ValueError('Date unavailable')
            price=getattr(day,f'price{n}')
        else: price=getattr(GiftTariff.objects.get_or_create(pk=1)[0],f'price{n}')
        if kind=='redeem':
            v=Voucher.objects.select_for_update().get(token=d['voucher'],active=True,used=False)
            if n!=v.purchase.riders or v.requests.filter(status__in=['new','confirmed']).exists(): raise ValueError('Voucher unavailable')
            price=v.purchase.price
        if price!=d['price']: raise ValueError('Price changed')
        obj=Request.objects.create(kind=kind,date=chosen,riders=n,levels=[KEYS[LEVELS.index(x['level'])] for x in d['participants']],price=price,name=d['name'],contact=d['contact'],recipient_name=d.get('recipient',''),voucher=v)
        TelegramDetails.objects.create(request=obj,chat_id=chat,participants=d['participants'])
        draft.data={};draft.save(update_fields=['data'])
        return obj.pk
@sync_to_async
def pending():
    return [(x.pk,x.request_id,x.request.kind,x.request.date,x.request.riders,x.request.price) for x in TelegramDetails.objects.select_related('request').filter(notified=False)[:50]]
@sync_to_async
def notified(pk): TelegramDetails.objects.filter(pk=pk).update(notified=True)
async def notifications(bot,manager):
    while True:
        try:
            for pk,rid,kind,day,n,price in await pending():
                await bot.send_message(manager,f'PROXVAT: новая заявка #{rid}\n{kind} | {day or "Открытая дата"} | {n} чел. | {price:,} UZS\nАнкета и контакты в Django Admin → Telegram details / Requests.')
                await notified(pk)
        except Exception: log.warning('Manager notification failed; will retry')
        await asyncio.sleep(20)
async def menu(m): await save(m.chat.id,{}); await m.answer('PROXVAT.UZ — эндуро для новичков и уверенных райдеров. Выберите действие.',reply_markup=kb(MENU))
async def ask(m,d,stage,prompt,opts=None):
    d['stage']=stage; await save(m.chat.id,d); await m.answer(prompt,reply_markup=kb(opts))
async def choose_date(m,d):
    ds=await dates()
    if not ds: await m.answer('Свободных дат пока нет. https://t.me/proxvatuz'); await menu(m); return
    await ask(m,d,'date','Выберите дату (ближайшие доступные):',[x.isoformat() for x in ds])
async def participant(m,d):
    i=d['index']; j=d['question']; _,prompt,opts=QUESTIONS[j]
    await ask(m,d,'participant',f'Участник {i+1}/{d["riders"]}: {prompt}',opts)
async def start_people(m,d):
    d.update(participants=[{} for _ in range(d['riders'])],index=0,question=0)
    if d['kind']=='gift': d['participants']=[]; await ask(m,d,'recipient','Имя получателя подарка (или Нет)',['Нет'])
    else: await participant(m,d)
async def confirm(m,d):
    try: d['price']=await quote(d)
    except (Day.DoesNotExist,Voucher.DoesNotExist): await m.answer('Дата или ваучер недоступны.'); await menu(m); return
    await ask(m,d,'confirm',f'Проверьте заявку: {d.get("date","Открытая дата")}, {d["riders"]} чел., {d["price"]:,} UZS. Контакт: {d["contact"]}. Менеджер согласует оплату.',['Подтвердить заявку','Отмена'])
class Command(BaseCommand):
    def handle(self,*args,**kwargs):
        token=os.getenv('TELEGRAM_BOT_TOKEN',''); manager=os.getenv('TELEGRAM_MANAGER_CHAT_ID','')
        if not token: raise CommandError('Set TELEGRAM_BOT_TOKEN in .env')
        asyncio.run(self.run(token,manager))
    async def run(self,token,manager):
        bot=Bot(token); dp=Dispatcher()
        @dp.message(TelegramCommand('id'),F.chat.type=='private')
        async def chatid(m): await m.answer(str(m.chat.id))
        @dp.message(CommandStart(),F.chat.type=='private')
        async def start(m):
            arg=(m.text or '').partition(' ')[2]
            if arg.startswith('v_'):
                try: v=await lookup(uuid.UUID(arg[2:]))
                except ValueError: v=None
                if v: await choose_date(m,dict(kind='redeem',voucher=arg[2:],riders=v['riders'])); return
            await menu(m)
        @dp.message(TelegramCommand('cancel'),F.chat.type=='private')
        async def cancel(m): await menu(m)
        @dp.message(F.chat.type=='private',F.text)
        async def handle(m:Message):
            t=m.text.strip(); d=await load(m.chat.id); s=d.get('stage')
            if t=='Отмена': await menu(m); return
            if not s:
                if t==MENU[0]: await choose_date(m,{'kind':'date'})
                elif t==MENU[1]: await ask(m,{'kind':'gift'},'riders','Количество участников',['1','2','3','4'])
                elif t==MENU[2]: await ask(m,{},'voucher','Введите UUID ваучера из ссылки или саму ссылку.')
                elif t==MENU[3]: await m.answer('300 см³, экипировка, трансфер, гид и обучение. https://proxvat.uz')
                elif t==MENU[4]: await m.answer('https://t.me/proxvatuz')
                else: await menu(m)
            elif s=='voucher':
                try: token=str(uuid.UUID(t.rstrip('/').split('/')[-1])); v=await lookup(token)
                except ValueError: v=None
                if not v: await m.answer('Ваучер недоступен. Проверьте ссылку.'); return
                await choose_date(m,dict(kind='redeem',voucher=token,riders=v['riders']))
            elif s=='date':
                if t not in [x.isoformat() for x in await dates()]: await m.answer('Выберите доступную дату.'); return
                d['date']=t
                if d['kind']=='redeem': await start_people(m,d)
                else: await ask(m,d,'riders','Количество участников',['1','2','3','4'])
            elif s=='riders':
                if t not in ['1','2','3','4']: await m.answer('Выберите от 1 до 4.'); return
                d['riders']=int(t); await start_people(m,d)
            elif s=='participant':
                i,j=d['index'],d['question']; key,_,opts=QUESTIONS[j]
                if opts and t not in opts: await m.answer('Выберите вариант.'); return
                if key in ('age','height','weight','shoe'):
                    limits={'age':(1,100),'height':(80,230),'weight':(20,250),'shoe':(20,55)}
                    try: val=int(t); lo,hi=limits[key]; assert lo<=val<=hi
                    except (ValueError,AssertionError): await m.answer('Введите корректное целое число.'); return
                if not t or len(t)>500: await m.answer('Введите короткий ответ.'); return
                d['participants'][i][key]=t; d['question']+=1
                if d['question']==len(QUESTIONS): d['question']=0; d['index']+=1
                if d['index']==d['riders']: await ask(m,d,'name','Имя контактного лица')
                else: await participant(m,d)
            elif s=='recipient':
                if len(t)>120: await m.answer('Не более 120 символов.'); return
                d['recipient']='' if t=='Нет' else t; await ask(m,d,'name','Ваше имя')
            elif s=='name':
                if not t or len(t)>120: await m.answer('Введите имя до 120 символов.'); return
                d['name']=t; await ask(m,d,'contact','Телефон или Telegram username для связи. Данные будут сохранены для организации поездки.')
            elif s=='contact':
                if not t or len(t)>120: await m.answer('Введите контакт до 120 символов.'); return
                d['contact']=t; await confirm(m,d)
            elif s=='confirm':
                if t!='Подтвердить заявку': await m.answer('Подтвердите заявку или выберите Отмена.'); return
                try: rid=await submit(m.chat.id,d)
                except (ValueError,Day.DoesNotExist,Voucher.DoesNotExist): await m.answer('Цена, дата или ваучер изменились. Начните заново.'); await menu(m); return
                await m.answer(f'Заявка #{rid} принята! Менеджер свяжется с вами по указанному контакту для согласования деталей и оплаты. https://t.me/proxvatuz'); await menu(m)
        task=asyncio.create_task(notifications(bot,int(manager))) if manager else None
        try: await dp.start_polling(bot,handle_as_tasks=False)
        finally:
            if task: task.cancel()
            await bot.session.close()
