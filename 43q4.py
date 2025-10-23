import logging
import sqlite3
from aiogram import Bot, Dispatcher, executor, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup

# Конфигурация
API_TOKEN = '8445402631:AAG7EhMBYzljYIawRiD8Wh0tICFVESrSKdY' # сюда блять токен бота @slivmenss
admin = 6893832048 # id админа, тобиж твой (взять тут - t.me/userinfobot)

# Инициализация базы данных и бота
storage = MemoryStorage()
logging.basicConfig(level=logging.INFO)
bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot, storage=storage)
connection = sqlite3.connect('data.db')
q = connection.cursor()

# Классы состояний
class st(StatesGroup):
    item = State()
    item2 = State()
    item3 = State()
    item4 = State()

# Функции
def join(chat_id):
    q.execute(f"SELECT * FROM users WHERE user_id = {chat_id}")
    result = q.fetchall()
    if len(result) == 0:
        sql = 'INSERT INTO users (user_id, block) VALUES ({}, 0)'.format(chat_id)
        q.execute(sql)
        connection.commit()

async def antiflood(*args, **kwargs):
    m = args[0]
    if m.chat.id == admin:
        pass
    else:
        await m.answer("Сработал антифлуд! Прекрати флудить и жди 3 секунды. Наш канал - @slivmenss")

# Клавиатуры
menu = types.ReplyKeyboardMarkup(resize_keyboard=True)
menu.add(
    types.KeyboardButton('👑 Админка')
)

adm = types.ReplyKeyboardMarkup(resize_keyboard=True)
adm.add(
    types.KeyboardButton('👿 ЧС'),
    types.KeyboardButton('✅ Добавить в ЧС'),
    types.KeyboardButton('❎ Убрать из ЧС')
)
adm.add(types.KeyboardButton('💬 Рассылка'))
adm.add('⏪ Назад')

back = types.ReplyKeyboardMarkup(resize_keyboard=True)
back.add(
    types.KeyboardButton('⏪ Отмена')
)

def fun(user_id):
    quest = types.InlineKeyboardMarkup(row_width=3)
    quest.add(
        types.InlineKeyboardButton(text='💬 Ответить', callback_data=f'{user_id}-ans'),
        types.InlineKeyboardButton(text='❎ Удалить', callback_data='ignor')
    )
    return quest

# Обработчики сообщений
@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    join(chat_id=message.chat.id)
    q.execute(f"SELECT block FROM users WHERE user_id = {message.chat.id}")
    result = q.fetchone()
    if result[0] == 0:
        if message.chat.id == admin:
            await message.answer('Добро пожаловать, @slivmenss.', reply_markup=menu)
        else:
            await message.answer('Приветствую @slivmenss, это бот-саппорт.\nНапиши мне свой вопрос и я отправлю его администрации.\nЗа спам/флуд - ЧС!')
    else:
        await message.answer('Ты получил пизду ублюдок')

@dp.message_handler(content_types=['text'], text='👑 Админка')
async def handfler(message: types.Message, state: FSMContext):
    join(chat_id=message.chat.id)
    q.execute(f"SELECT block FROM users WHERE user_id = {message.chat.id}")
    result = q.fetchone()
    if result[0] == 0:
        if message.chat.id == admin:
            await message.answer('Добро пожаловать в админ-панель.', reply_markup=adm)

@dp.message_handler(content_types=['text'], text='⏪ Назад')
async def handledr(message: types.Message, state: FSMContext):
    await message.answer('Добро пожаловать, Ублюдок.', reply_markup=menu)

@dp.message_handler(content_types=['text'], text='👿 ЧС')
async def handlaer(message: types.Message, state: FSMContext):
    join(chat_id=message.chat.id)
    q.execute(f"SELECT block FROM users WHERE user_id = {message.chat.id}")
    result = q.fetchone()
    if result[0] == 0:
        if message.chat.id == admin:
            q.execute(f"SELECT * FROM users WHERE block == 1")
            result = q.fetchall()
            sl = []
            for index in result:
                i = index[0]
                sl.append(i)

            ids = '\n'.join(map(str, sl))
            await message.answer(f'ID пользователей в ЧС:\n{ids}')

@dp.message_handler(content_types=['text'], text='✅ Добавить в ЧС')
async def hanadler(message: types.Message, state: FSMContext):
    join(chat_id=message.chat.id)
    q.execute(f"SELECT block FROM users WHERE user_id = {message.chat.id}")
    result = q.fetchone()
    if result[0] == 0:
        if message.chat.id == admin:
            await message.answer('Введите id пользователя, которого нужно заблокировать.\nДля отмены нажмите кнопку ниже', reply_markup=back)
            await st.item3.set()

@dp.message_handler(content_types=['text'], text='❎ Убрать из ЧС')
async def hfandler(message: types.Message, state: FSMContext):
    join(chat_id=message.chat.id)
    q.execute(f"SELECT block FROM users WHERE user_id = {message.chat.id}")
    result = q.fetchone()
    if result[0] == 0:
        if message.chat.id == admin:
            await message.answer('Введите id пользователя, которого нужно разблокировать.\nДля отмены нажмите кнопку ниже', reply_markup=back)
            await st.item4.set()

@dp.message_handler(content_types=['text'], text='💬 Рассылка')
async def hangdler(message: types.Message, state: FSMContext):
    join(chat_id=message.chat.id)
    q.execute(f"SELECT block FROM users WHERE user_id = {message.chat.id}")
    result = q.fetchone()
    if result[0] == 0:
        if message.chat.id == admin:
            await message.answer('Введите текст для рассылки.\n\nДля отмены нажми блять на кнопку ниже', reply_markup=back)
            await st.item.set()

@dp.message_handler(content_types=['text'])
@dp.throttled(antiflood, rate=3)
async def h(message: types.Message, state: FSMContext):
    join(chat_id=message.chat.id)
    q.execute(f"SELECT block FROM users WHERE user_id = {message.chat.id}")
    result = q.fetchone()
    if result[0] == 0:
        if message.chat.id == admin:
            pass
        else:
            await message.answer('Сообщение Улител.')
            await bot.send_message(admin, f"<b>Получен новый вопрос!</b>\n<b>От:</b> {message.from_user.mention}\nID: {message.chat.id}\n<b>Сообщение:</b> {message.text}", reply_markup=fun(message.chat.id), parse_mode='HTML')
    else:
        await message.answer('@slivmenss ты получил пизду в боте еблан.')

# Обработчики callback-запросов
@dp.callback_query_handler(lambda call: True)
async def cal(call, state: FSMContext):
    if 'ans' in call.data:
        a = call.data.index('-ans')
        ids = call.data[:a]
        await call.message.answer('Введите ответ @slivmenss:', reply_markup=back)
        await st.item2.set() # админ отвечает пользователю
        await state.update_data(uid=ids)
    elif 'ignor' in call.data:
        await call.answer('Удалено')
        await bot.delete_message(call.message.chat.id, call.message.message_id)
        await state.finish()

# Обработчики состояний
@dp.message_handler(state=st.item2)
async def proc(message: types.Message, state: FSMContext):
    if message.text == '⏪ Отмена':
        await message.answer('Отмена! Возвращаю назад.', reply_markup=menu)
        await state.finish()
    else:
        await message.answer('Сообщение отправлено.', reply_markup=menu)
        data = await state.get_data()
        id = data.get("uid")
        await state.finish()
        await bot.send_message(id, 'Вам поступил ответ от администратора:\n\nТекст: {}'.format(message.text))

@dp.message_handler(state=st.item)
async def process_name(message: types.Message, state: FSMContext):
    q.execute(f'SELECT user_id FROM users')
    row = q.fetchall()
    connection.commit()
    text = message.text
    if message.text == '⏪ Отмена':
        await message.answer('Отмена! Возвращаю назад.', reply_markup=adm)
        await state.finish()
    else:
        info = row
        await message.answer('Рассылка начата!', reply_markup=adm)
        for i in range(len(info)):
            try:
                await bot.send_message(info[i][0], str(text))
            except:
                pass
        await message.answer('Рассылка завершена!', reply_markup=adm)
        await state.finish()

@dp.message_handler(state=st.item3)
async def proce(message: types.Message, state: FSMContext):
    if message.text == '⏪ Отмена':
        await message.answer('Отмена! Возвращаю назад.', reply_markup=adm)
        await state.finish()
    else:
        if message.text.isdigit():
            q.execute(f"SELECT block FROM users WHERE user_id = {message.text}")
            result = q.fetchall()
            connection.commit()
            if len(result) == 0:
                await message.answer('Такой пользователь не найден в базе данных.', reply_markup=adm)
                await state.finish()
            else:
                a = result[0]
                id = a[0]
                if id == 0:
                    q.execute(f"UPDATE users SET block = 1 WHERE user_id = {message.text}")
                    connection.commit()
                    await message.answer('Пользователь успешно Ёбнулся.', reply_markup=adm)
                    await state.finish()
                    await bot.send_message(message.text, 'Ты получил пизду от администрацией.')
                else:
                    await message.answer('Данный пользователь уже получил Хуй', reply_markup=adm)
                    await state.finish()
        else:
            await message.answer('Эйй @slivmenss!,Ты вводишь буквы...\nВведи ID')

@dp.message_handler(state=st.item4)
async def proc(message: types.Message, state: FSMContext):
    if message.text == '⏪ Отмена':
        await message.answer('Отмена! Возвращаю назад.', reply_markup=adm)
        await state.finish()
    else:
        if message.text.isdigit():
            q.execute(f"SELECT block FROM users WHERE user_id = {message.text}")
            result = q.fetchall()
            connection.commit()
            if len(result) == 0:
                await message.answer('Такой пользователь не найден в базе данных.', reply_markup=adm)
                await state.finish()
            else:
                a = result[0]
                id = a[0]
                if id == 1:
                    q.execute(f"UPDATE users SET block = 0 WHERE user_id = {message.text}")
                    connection.commit()
                    await message.answer('Пользователь успешно разбанен.', reply_markup=adm)
                    await state.finish()
                    await bot.send_message(message.text, 'Вы были разблокированы администрацией.')
                else:
                    await message.answer('Данный пользователь не получил пизду.', reply_markup=adm)
                    await state.finish()
        else:
            await message.answer('@slivmenss,Ты вводишь буквы...\nВведи ID')

if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True)