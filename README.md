# PROXVAT.UZ — Sprint 1
Локальный прототип, не для production. Docker Desktop должен быть запущен.

```sh
cp .env.example .env
docker compose up -d --build
docker compose exec web python manage.py seed_demo
docker compose exec web python manage.py createsuperuser
```
Откройте http://localhost:8000/ и http://localhost:8000/admin/. Даты и четыре групповых тарифа редактируются в разделе «Даты выездов». Команда seed_demo добавляет выходные на 90 дней, не изменяя существующие записи. Цены демонстрационные. Календарь рассчитывает цену, но не создаёт заявки и не удерживает даты. Бот, реальное бронирование, фотографии, редактор контента, production-конфигурация и аналитика — следующие этапы. SEO-метаданные присутствуют, индексация намеренно запрещена до запуска. Не публикуйте этот dev-сервер. Перед запуском нужны HTTPS, секреты, DEBUG=False, production WSGI, резервные копии и проверка персональных данных.

```sh
docker compose logs -f web
docker compose down
```
