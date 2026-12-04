from django.contrib import admin
from django.urls import path
from django.shortcuts import redirect
from booking.views import home, robots, sitemap
from booking.communication import success, voucher_page
urlpatterns=[path('<str:lang>/success/<uuid:token>/',success,name='booking_success'),path('<str:lang>/voucher/<uuid:token>/',voucher_page,name='voucher_page'),path('',lambda r:redirect('/ru/')),path('admin/',admin.site.urls),path('robots.txt',robots),path('sitemap.xml',sitemap),path('<str:lang>/',home)]
