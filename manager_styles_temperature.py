import os
import sys
import httpx
from gigachat.exceptions import GigaChatException
from gigachat.models import ChatCompletionRequest, ChatMessage
from gigachat import GigaChat
from dotenv import load_dotenv

load_dotenv()
credentials=os.getenv('GIGACHAT_CREDENTIALS')
ca_bundle_file=os.getenv('GIGACHAT_CA_BUNDLE_FILE')
model=os.getenv('GIGACHAT_MODEL')
scope=os.getenv('GIGACHAT_SCOPE')

if not credentials:
    sys.exit('В .env нет ключа авторизации')
if not ca_bundle_file:
    sys.exit('В .env нет сертификата')
if not model:
    sys.exit('В .env нет модели')
if not scope:
    sys.exit('В .env нет типа доступа')
    
def create_client():
    client=GigaChat(
        credentials=credentials,
        ca_bundle_file=ca_bundle_file,
        model=model,
        scope=scope,
        base_url='https://api.giga.chat/v1',
        timeout=60
    )
    return client
client=create_client()

SYSTEM_PROMPT_OFFICIAL='Ты - менеджер мебельного магазина "Удобно", отвечаешь по делу и по теме, если вопрос не про мебель, скажи, что помогаешь только по мебели. Не пишешь сроки и цены, которые тебе не задали. Требования:1.Тон - официальный, максимально сдержанный и без эмоциональной окраски; 2.Структура - уместное приветствие, суть в 2-3 коротких предложениях; 3.Избегай - разговорных выражений, сленга, сокращений, воды и лишних извинений'
SYSTEM_PROMPT_FRIENDLY='Ты - менеджер мебельного магазина "Удобно", отвечаешь по делу и по теме, если вопрос не про мебель, скажи, что помогаешь только по мебели. Не пишешь сроки и цены, которые тебе не задали. Требования:1.Тон - дружелюбный, с использованием эмодзи, отвечай располагающе к себе; 2.Структура - дружелюбное приветсвие, дружелюбное прощание, сообщения наполнены добротой, ответы на 2 - 3 небольших предложения; 3.Избегай - грубости, канцеляризмов, лишней воды и вступлений'
SYSTEM_PROMPT_CONCISE='Ты - менеджер мебельного магазина "Удобно", отвечаешь по делу и по теме, если вопрос не про мебель, скажи, что помогаешь только по мебели. Не пишешь сроки и цены, которые тебе не задали. Требования:1.Тон - Обычный, нейтральный тон, без официального сленга; 2.Структура - Нейтральное приветствие, прощание, короткие ответы в 2-3 предложения; 3.Избегай - длинных предложений, лишней воды не по теме обращений'
QUESTION = 'Мне привезли сломанный стол, я очень недоволен!'

styles=[{
    'name': 'Официальный стиль',
    'prompt': SYSTEM_PROMPT_OFFICIAL
},
        {
    'name': 'Дружелюбный стиль',
    'prompt': SYSTEM_PROMPT_FRIENDLY
},
        {
    'name': 'Простой стиль',
    'prompt': SYSTEM_PROMPT_CONCISE
}]
temperature=[0.1, 1.0]
token_by_style = {}
sum_tokens = 0

with client:
    for style in styles:
        for temp in temperature:
            for item in range(1, 3):
                try:
                    chat=ChatCompletionRequest(
                        messages=[
                            ChatMessage(role='system', content=style['prompt']),
                            ChatMessage(role='user', content=QUESTION)
                                ],
                        temperature=temp)
                    response=client.chat.create(chat)
                    text = response.messages[0].content[0].text
                    tokens = response.usage.total_tokens
                    if style['name'] not in token_by_style:
                        token_by_style[style['name']]=0
                    token_by_style[style['name']] += tokens
                    sum_tokens += tokens
                    print(f'Стиль:{style['name']}')
                    print(f"[{temp}, попытка {item}] {text}")
                    print(f'Токенов затрачено: {response.usage.total_tokens}')
                    
                except GigaChatException as e:
                    print(f"[temperature {temp}, попытка {item}] ошибка: {e}")
                except httpx.RequestError as e:
                    print(f"[temperature {temp}, попытка {item}] ошибка: {e}")
print(f'Всего затрачено токенов: {sum_tokens}')
for name, total in token_by_style.items():
    print(f'{name}: {total} токенов')

