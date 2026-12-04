from django.db import migrations, models
import django.db.models.deletion
class Migration(migrations.Migration):
    dependencies=[('booking','0003_request_recipient_name')]
    operations=[migrations.CreateModel(name='TelegramDetails',fields=[('id',models.BigAutoField(primary_key=True,serialize=False)),('chat_id',models.BigIntegerField()),('participants',models.JSONField(default=list)),('notified',models.BooleanField(default=False)),('request',models.OneToOneField(on_delete=django.db.models.deletion.CASCADE,related_name='telegram_details',to='booking.request'))]),migrations.CreateModel(name='TelegramDraft',fields=[('id',models.BigAutoField(primary_key=True,serialize=False)),('chat_id',models.BigIntegerField(unique=True)),('data',models.JSONField(default=dict))])]
