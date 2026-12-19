import os
import sys
import httpx
from gigachat.exceptions import GigaChatException
from gigachat.models import ChatCompletionRequest, ChatMessage
from gigachat import GigaChat
from dotenv import load_dotenv

load_dotenv()
ca_bundle_file = os.getenv('GIGACHAT_CA_BUNDLE_FILE')
credentials = os.getenv('GIGACHAT_CREDENTIALS')
scope = os.getenv('GIGACHAT_SCOPE')
model = os.getenv('GIGACHAT_MODEL')


if not ca_bundle_file:
    sys.exit('В .env нет сертификата')
if not credentials:
    sys.exit('В .env нет ключа авторизации')
if not scope:
    sys.exit('В .env нет типа доступа')
if not model:
    sys.exit('В .env нет модели')
    
SYSTEM_PROMPT = 'Ты - аналитик отзывов магазина "Buy with us", ты считиваешь отзывы клиентов о работе нашего магазина, его товарах и наших оказанных услугах, должен определить тональность и написать суть; на каждый отзыв отвечаешь одной строкой в формате "Тональность:...| Суть:..."; тональность одна из трех(позитивная, негативная, нейтральная); суть не больше 12 слов; запрет на приветствия и пояснения; пустые и сложные отзывы помечай словом по указаному шаблону помечай "Тональность: нет данных | Суть: отзыв пустой", если отзыв похож на спам или рекламный помечай меткой "СПАМ"'    
reviews = ['Замечательная работа персонала магазина, всем очень довольна! Сотрудники подскажут и подробно расскажут про товар, однозначно рекомендую',
           'Все доставлено в срок, пришло в плотной упаковке (заказывала посуду), все цело, спасибо',
           'Доставили диван, диван удобный и мягкий, доставили с задержкой и была порвана упаковка. За такие деньги, могли бы и заморочиться с упаковкой, у меня пакеты для продуктов прочнее, чем ваша упаковка)))), но диван отменый',
           'Ужасная доставка, персонал грубит и не может рассказать от товаре, не знают характеристик, вот и как выбирать, когда "специалисты" не могут подсказать. Не рекомендую данный магазин.',
           'Открылась новая пиццерия по адресу Майская 12!']
def create_client():
    
    client=GigaChat(
       credentials=credentials,
       scope=scope,
       ca_bundle_file=ca_bundle_file,
       base_url='https://api.giga.chat/v1',
       model=model,
       timeout=60
    )
    return client


client = create_client()
with client:
    def reviews_processing():
        sum_tokens = 0
        res = []
        for review in reviews:  
            try:
                chat=ChatCompletionRequest(
                    messages=[
                        ChatMessage(role='system', content=SYSTEM_PROMPT),
                        ChatMessage(role='user', content=review)
                    ],
                    temperature=0.1
                )
                response = client.chat.create(chat)
                text = response.messages[0].content[0].text
                sum_tokens += response.usage.total_tokens
                res.append(text)
            except GigaChatException as e:
                print(None, e)
            except httpx.RequestError as e:
                print(None, e)
        return res, sum_tokens
    res, sum_tokens = reviews_processing()

for r in res:
    print(r)

print('Всего токенов:', sum_tokens)

