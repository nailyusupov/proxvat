from django.db import migrations, models
class Migration(migrations.Migration):
    initial=True
    dependencies=[]
    operations=[migrations.CreateModel(name='Day',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('date',models.DateField(unique=True)),('available',models.BooleanField(default=True)),('price1',models.PositiveIntegerField(default=1500000)),('price2',models.PositiveIntegerField(default=2600000)),('price3',models.PositiveIntegerField(default=3600000)),('price4',models.PositiveIntegerField(default=4400000))],options={'ordering':['date'],'verbose_name':'Дата выезда','verbose_name_plural':'Даты выездов'})]
