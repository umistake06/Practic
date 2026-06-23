import telebot
from datetime import datetime
import os

import db
import keyboards
import stats_logic

user_data = {}

def register_handlers(bot: telebot.TeleBot):

    @bot.message_handler(commands=['start', 'help'])
    def send_welcome(message):
        user_id = message.chat.id
        username = message.from_user.username or message.from_user.first_name
        
        db.add_user(user_id, username)
        
        bot.send_message(
            user_id, 
            f"Привет! Я помогу тебе вести дневник настроения и продуктивности. "
            f"Используй кнопки ниже, чтобы управлять ботом.", 
            reply_markup=keyboards.get_main_menu()
        )

    @bot.message_handler(func=lambda message: True)
    def handle_messages(message):
        user_id = message.chat.id
        
        if message.text == "📝 Добавить запись":
            bot.send_message(
                user_id, 
                "Оцени своё настроение прямо сейчас от 1 до 5:", 
                reply_markup=keyboards.get_rating_keyboard()
            )
            user_data[user_id] = {'step': 'waiting_for_mood'}
            
        elif message.text == "📊 Посмотреть статистику":
            bot.send_message(user_id, "Генерирую график, подожди секунду...")
            
            photo_path = stats_logic.generate_stats_plot(user_id)
            
            if photo_path and os.path.exists(photo_path):
                with open(photo_path, 'rb') as photo:
                    bot.send_photo(user_id, photo, caption="Вот твоя статистика за всё время!")
                os.remove(photo_path) 
            else:
                bot.send_message(user_id, "У тебя пока нет записей. Добавь хотя бы одну, чтобы увидеть график!")
        else:
            bot.send_message(user_id, "Пожалуйста, используй кнопки главного меню.")

    @bot.callback_query_handler(func=lambda call: True)
    def handle_callbacks(call):
        user_id = call.message.chat.id
        
        if user_id not in user_data:
            bot.send_message(user_id, "Опрос устарел. Нажмите кнопку 'Добавить запись' снова.")
            return

        rating = int(call.data.split("_")[1])

        if user_data[user_id]['step'] == 'waiting_for_mood':
            user_data[user_id]['mood'] = rating
            user_data[user_id]['step'] = 'waiting_for_prod'
            
            bot.edit_message_text(
                chat_id=user_id, 
                message_id=call.message.message_id, 
                text=f"Настроение записано: {rating}★\nТеперь оцени свою продуктивность от 1 до 5:", 
                reply_markup=keyboards.get_rating_keyboard()
            )
            
        elif user_data[user_id]['step'] == 'waiting_for_prod':
            user_data[user_id]['productivity'] = rating
            user_data[user_id]['step'] = 'waiting_for_notes'
            
            bot.edit_message_text(
                chat_id=user_id, 
                message_id=call.message.message_id, 
                text=f"Продуктивность записана: {rating}★\nНапиши небольшую заметку (что за сегодня сделал, какие мысли?):"
            )
            bot.register_next_step_handler(call.message, process_notes_and_save)

    def process_notes_and_save(message):
        user_id = message.chat.id
        notes_text = message.text
        
        if user_id in user_data and user_data[user_id]['step'] == 'waiting_for_notes':
            mood = user_data[user_id]['mood']
            prod = user_data[user_id]['productivity']
            date_str = datetime.now().strftime("%Y-%m-%d")
            
            db.add_record(user_id, date_str, mood, prod, notes_text)
            
            del user_data[user_id]
            
            bot.send_message(
                user_id, 
                "✅ Запись успешно сохранена в дневник!", 
                reply_markup=keyboards.get_main_menu()
            )
        else:
            bot.send_message(user_id, "Произошла ошибка при сохранении. Попробуй заново.")