from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies=[('booking','0002_gifts')]
    operations=[migrations.AddField(model_name='request',name='recipient_name',field=models.CharField(blank=True,default='',max_length=120))]
