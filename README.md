# GigaChat Practice 2

Проект содержит два задания:
- `reviews_sentiment.py` — анализ тональности и сути отзывов клиентов через GigaChat.
- `manager_styles_temperature.py` — сравнение трёх стилей ответа менеджера при temperature 0.1 и 1.0.

## Запуск
1. Установите зависимости: `pip install -r requirements.txt`
2. Создайте `.env` с переменными: `GIGACHAT_CREDENTIALS`, `GIGACHAT_CA_BUNDLE_FILE`, `GIGACHAT_SCOPE`, `GIGACHAT_MODEL`.
3. Запустите: `python reviews_sentiment.py` или `python manager_styles_temperature.py`.