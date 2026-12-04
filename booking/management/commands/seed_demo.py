from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils.timezone import localdate
from booking.models import Day
class Command(BaseCommand):
    help='Create demo weekend dates for the next 90 days without overwriting existing dates'
    def handle(self,*args,**kwargs):
        for i in range(1,91):
            d=localdate()+timedelta(days=i)
            if d.weekday()>=5: Day.objects.get_or_create(date=d)
        self.stdout.write(self.style.SUCCESS('Demo dates ready'))
