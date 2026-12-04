from django.http import HttpResponse
from django.db import connection

def healthz(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return HttpResponse("ok", content_type="text/plain")

from django.contrib import admin
from django.urls import path
from django.shortcuts import redirect
from booking.views import home, robots, sitemap
from booking.communication import success, voucher_page, success_clean
urlpatterns=[path("google9ab6b082131961aa.html",lambda r:HttpResponse("google-site-verification: google9ab6b082131961aa.html",content_type="text/plain")),path("<str:lang>/success/",success_clean,name="booking_success_clean"),path("healthz/",healthz),path('<str:lang>/success/<uuid:token>/',success,name='booking_success'),path('<str:lang>/voucher/<uuid:token>/',voucher_page,name='voucher_page'),path('',lambda r:redirect('/ru/')),path('admin/',admin.site.urls),path('robots.txt',robots),path('sitemap.xml',sitemap),path('<str:lang>/',home)]
