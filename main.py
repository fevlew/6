import asyncio
import logging
from datetime import datetime
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from app.config import config
from static.emoji import E
from keyboards.inline import *
from games.all_games import *
from database.storage import (
    users_db, get_user, can_claim_daily, format_balance, 
    save_data, check_vip, get_vip_remaining, add_vip
)
from handlers import admin as admin_handlers

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot = Bot(token=config.token)
dp = Dispatcher(storage=MemoryStorage())
dp.include_router(admin_handlers.router)


class GameStates(StatesGroup):
    dice_type = State()
    dice_number = State()
    roulette_type = State()
    roulette_number = State()
    crash_mult = State()


@dp.message(CommandStart())
async def cmd_start(message: Message):
    user = get_user(message.from_user.id)
    if user["is_banned"]:
        await message.answer(f"{E.CROSS} Вы забанены!")
        return
    
    vip = "👑 " if check_vip(user) else ""
    text = f"""{E.FIRE} <b>ERAFOX CASINO</b>

{vip}{E.COIN} Баланс: {format_balance(user['coins'])}

{E.SLOT} Слоты • {E.DICE} Кубик • {E.ROULETTE} Рулетка
{E.ROCKET} Краш • {E.BASKETBALL} Баскетбол • {E.DART} Дартс

{E.GIFT} Бонус: {config.welcome_bonus} монет!"""
    
    await message.answer(text, reply_markup=main_menu(user["coins"]), parse_mode="HTML")


@dp.callback_query(F.data == "menu")
async def show_menu(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    vip = "👑 " if check_vip(user) else ""
    text = f"""{E.FIRE} <b>Меню</b>

{vip}{E.MONEY} Баланс: {format_balance(user['coins'])}
🎮 Игр: {user['total_games']}
{E.WIN} Побед: {user['total_wins']}"""
    
    await callback.message.edit_text(text, reply_markup=main_menu(user["coins"]), parse_mode="HTML")
    await callback.answer()


# ========== СЛОТЫ ==========
@dp.callback_query(F.data == "game:slots")
async def slots_menu(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    text = f"""{E.SLOT} <b>СЛОТЫ</b>

{E.MONEY} Баланс: {format_balance(user['coins'])}

🎰 <b>ВЫПЛАТЫ:</b>
7️⃣7️⃣7️⃣ = x50 🔥 ДЖЕКПОТ
🎰🎰🎰 = x25 (BAR)
🍇🍇🍇 = x10
🍋🍋🍋 = x5

✨ <b>БОНУС:</b>
7️⃣7️⃣ = x3 | 🎰🎰 = x2"""
    
    await callback.message.edit_text(text, reply_markup=bet_menu("slots"), parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data.startswith("bet:slots:"))
async def play_slots(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    bet = int(callback.data.split(":")[2])
    
    if user["coins"] < bet:
        await callback.answer(f"{E.CROSS} Недостаточно монет!", show_alert=True)
        return
    
    user["coins"] -= bet
    user["total_games"] += 1
    user["total_wagered"] += bet
    
    dice_msg = await callback.message.answer_dice(emoji="🎰")
    await asyncio.sleep(3)
    
    dice_value = dice_msg.dice.value
    result = SlotsGame.check_result(dice_value, bet)
    s1, s2, s3 = result.symbols
    
    if result.won:
        win = result.win_amount
        if check_vip(user):
            win = int(win * 1.5)
        user["coins"] += win
        user["total_wins"] += 1
        user["total_won"] += win
        
        text = f"""[ {s1} | {s2} | {s3} ]

{result.description}

🎉 <b>ВЫИГРЫШ x{result.multiplier}!</b>
{E.MONEY} +{format_balance(win)}
{E.COIN} Баланс: {format_balance(user['coins'])}"""
    else:
        text = f"""[ {s1} | {s2} | {s3} ]

{result.description}

{E.LOSE} -{format_balance(bet)}
{E.COIN} Баланс: {format_balance(user['coins'])}"""
    
    save_data()
    await callback.message.answer(text, reply_markup=play_again("slots"), parse_mode="HTML")
    await callback.answer()


# ========== КУБИК ==========
@dp.callback_query(F.data == "game:dice")
async def dice_menu_cb(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    text = f"""{E.DICE} <b>КУБИК</b>

{E.MONEY} Баланс: {format_balance(user['coins'])}

{E.HUNDRED} Точное x5.5
{E.CHART_UP} Больше | {E.CHART_DOWN} Меньше
2️⃣4️⃣6️⃣ Чёт x1.9 | 1️⃣3️⃣5️⃣ Нечёт x1.9"""
    
    await callback.message.edit_text(text, reply_markup=dice_menu(), parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data.startswith("dice:"))
async def dice_type_selected(callback: CallbackQuery, state: FSMContext):
    bet_type = callback.data.split(":")[1]
    await state.update_data(dice_type=bet_type)
    
    if bet_type in ["even", "odd"]:
        text = f"{E.DICE} {'Чётное' if bet_type == 'even' else 'Нечётное'} x1.9\n\nВыберите ставку:"
        await callback.message.edit_text(text, reply_markup=bet_menu(f"dice_{bet_type}"), parse_mode="HTML")
    else:
        await callback.message.edit_text(f"{E.DICE} Выберите число:", reply_markup=dice_numbers(bet_type), parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data.startswith("dice_num:"))
async def dice_num_selected(callback: CallbackQuery, state: FSMContext):
    parts = callback.data.split(":")
    bet_type, number = parts[1], int(parts[2])
    await state.update_data(dice_type=bet_type, dice_number=number)
    
    if bet_type == "exact":
        mult = 5.5
    elif bet_type == "more":
        mult = DiceGame.calculate_multiplier(DiceBetType.MORE_THAN, number)
    else:
        mult = DiceGame.calculate_multiplier(DiceBetType.LESS_THAN, number)
    
    text = f"{E.DICE} x{mult}\n\nВыберите ставку:"
    await callback.message.edit_text(text, reply_markup=bet_menu(f"dice_{bet_type}_{number}"), parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data.startswith("bet:dice"))
async def play_dice(callback: CallbackQuery, state: FSMContext):
    user = get_user(callback.from_user.id)
    bet = int(callback.data.split(":")[-1])
    
    if user["coins"] < bet:
        await callback.answer(f"{E.CROSS} Недостаточно монет!", show_alert=True)
        return
    
    data = await state.get_data()
    bet_type_str = data.get("dice_type", "even")
    number = data.get("dice_number", 0)
    
    type_map = {
        "exact": DiceBetType.EXACT, 
        "more": DiceBetType.MORE_THAN, 
        "less": DiceBetType.LESS_THAN, 
        "even": DiceBetType.EVEN, 
        "odd": DiceBetType.ODD
    }
    bet_type = type_map.get(bet_type_str, DiceBetType.EVEN)
    
    await callback.message.answer(f"{E.LOADING} Бросаем кубик...")
    dice_msg = await callback.message.answer_dice(emoji="🎲")
    
    user["coins"] -= bet
    user["total_games"] += 1
    user["total_wagered"] += bet
    
    await asyncio.sleep(2.5)
    
    result = dice_msg.dice.value
    won = DiceGame.check_win(result, bet_type, number)
    
    if won:
        mult = DiceGame.calculate_multiplier(bet_type, number)
        win = int(bet * mult)
        if check_vip(user):
            win = int(win * 1.5)
        user["coins"] += win
        user["total_wins"] += 1
        user["total_won"] += win
        text = f"""{E.DICE} <b>Выпало: {result}</b>

{E.WIN} ВЫИГРЫШ! x{mult}
{E.MONEY} +{format_balance(win)}
{E.COIN} Баланс: {format_balance(user['coins'])}"""
    else:
        text = f"""{E.DICE} <b>Выпало: {result}</b>

{E.LOSE} Проигрыш
{E.MONEY} -{format_balance(bet)}
{E.COIN} Баланс: {format_balance(user['coins'])}"""
    
    save_data()
    await callback.message.answer(text, reply_markup=play_again("dice"), parse_mode="HTML")
    await state.clear()
    await callback.answer()


# ========== РУЛЕТКА ==========
@dp.callback_query(F.data == "game:roulette")
async def roulette_menu_cb(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    text = f"""{E.ROULETTE} <b>РУЛЕТКА</b>

{E.MONEY} Баланс: {format_balance(user['coins'])}

🔢 Число x35
🔴 Красное / ⚫ Чёрное x1.9
2️⃣ Чёт / 1️⃣ Нечёт x1.9"""
    
    await callback.message.edit_text(text, reply_markup=roulette_menu(), parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data.startswith("roulette:"))
async def roulette_type_selected(callback: CallbackQuery, state: FSMContext):
    bet_type = callback.data.split(":")[1]
    await state.update_data(roulette_type=bet_type)
    
    if bet_type == "number":
        await callback.message.edit_text(f"{E.ROULETTE} Выберите число 0-36:", reply_markup=roulette_numbers(), parse_mode="HTML")
    else:
        await callback.message.edit_text(f"{E.ROULETTE} x1.9\n\nВыберите ставку:", reply_markup=bet_menu(f"roulette_{bet_type}"), parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data.startswith("roulette_num:"))
async def roulette_num_selected(callback: CallbackQuery, state: FSMContext):
    number = int(callback.data.split(":")[1])
    await state.update_data(roulette_number=number)
    await callback.message.edit_text(f"{E.ROULETTE} Число {number} x35\n\nВыберите ставку:", reply_markup=bet_menu(f"roulette_number_{number}"), parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data.startswith("bet:roulette"))
async def play_roulette(callback: CallbackQuery, state: FSMContext):
    user = get_user(callback.from_user.id)
    bet = int(callback.data.split(":")[-1])
    
    if user["coins"] < bet:
        await callback.answer(f"{E.CROSS} Недостаточно монет!", show_alert=True)
        return
    
    data = await state.get_data()
    bet_type_str = data.get("roulette_type", "red")
    number = data.get("roulette_number", 0)
    
    type_map = {
        "number": RouletteBetType.NUMBER, 
        "red": RouletteBetType.RED, 
        "black": RouletteBetType.BLACK, 
        "even": RouletteBetType.EVEN, 
        "odd": RouletteBetType.ODD, 
        "low": RouletteBetType.LOW, 
        "high": RouletteBetType.HIGH
    }
    bet_type = type_map.get(bet_type_str, RouletteBetType.RED)
    
    await callback.message.answer(f"{E.LOADING} Крутим рулетку...")
    
    user["coins"] -= bet
    user["total_games"] += 1
    user["total_wagered"] += bet
    
    await asyncio.sleep(2)
    
    result = RouletteGame.spin(bet, bet_type, number if bet_type == RouletteBetType.NUMBER else None)
    
    if result.won:
        win = result.win_amount
        if check_vip(user):
            win = int(win * 1.5)
        user["coins"] += win
        user["total_wins"] += 1
        user["total_won"] += win
        text = f"""{E.ROULETTE} <b>{result.description}</b>

{E.WIN} ВЫИГРЫШ! x{result.multiplier}
{E.MONEY} +{format_balance(win)}
{E.COIN} Баланс: {format_balance(user['coins'])}"""
    else:
        text = f"""{E.ROULETTE} <b>{result.description}</b>

{E.LOSE} Проигрыш
{E.MONEY} -{format_balance(bet)}
{E.COIN} Баланс: {format_balance(user['coins'])}"""
    
    save_data()
    await callback.message.answer(text, reply_markup=play_again("roulette"), parse_mode="HTML")
    await state.clear()
    await callback.answer()


# ========== КРАШ ==========
@dp.callback_query(F.data == "game:crash")
async def crash_menu_cb(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    text = f"""{E.ROCKET} <b>КРАШ</b>

{E.MONEY} Баланс: {format_balance(user['coins'])}

{E.INFO} Выберите множитель для вывода:
Чем выше — тем рискованнее!"""
    
    await callback.message.edit_text(text, reply_markup=crash_menu(), parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data.startswith("crash:"))
async def crash_mult_selected(callback: CallbackQuery, state: FSMContext):
    mult = float(callback.data.split(":")[1])
    await state.update_data(crash_mult=mult)
    await callback.message.edit_text(f"{E.ROCKET} Вывод на x{mult}\n\nВыберите ставку:", reply_markup=bet_menu(f"crash_{mult}"), parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data.startswith("bet:crash"))
async def play_crash(callback: CallbackQuery, state: FSMContext):
    user = get_user(callback.from_user.id)
    bet = int(callback.data.split(":")[-1])
    
    if user["coins"] < bet:
        await callback.answer(f"{E.CROSS} Недостаточно монет!", show_alert=True)
        return
    
    data = await state.get_data()
    cashout = data.get("crash_mult", 2.0)
    
    await callback.message.answer(f"{E.ROCKET} Ракета стартует...")
    
    user["coins"] -= bet
    user["total_games"] += 1
    user["total_wagered"] += bet
    
    await asyncio.sleep(1.5)
    
    result = CrashGame.play(bet, cashout)
    
    if result.won:
        win = result.win_amount
        if check_vip(user):
            win = int(win * 1.5)
        user["coins"] += win
        user["total_wins"] += 1
        user["total_won"] += win
        text = f"""{E.ROCKET} <b>Краш на x{result.multiplier}</b>

{E.WIN} УСПЕЛ! Вывел на x{cashout}
{E.MONEY} +{format_balance(win)}
{E.COIN} Баланс: {format_balance(user['coins'])}"""
    else:
        text = f"""{E.ROCKET} <b>Краш на x{result.multiplier}</b>

{E.BOOM} НЕ УСПЕЛ! Хотел x{cashout}
{E.MONEY} -{format_balance(bet)}
{E.COIN} Баланс: {format_balance(user['coins'])}"""
    
    save_data()
    await callback.message.answer(text, reply_markup=play_again("crash"), parse_mode="HTML")
    await state.clear()
    await callback.answer()


# ========== БАСКЕТБОЛ / ДАРТС ==========
@dp.callback_query(F.data.startswith("game:basketball") | F.data.startswith("game:darts"))
async def sport_menu(callback: CallbackQuery):
    game = callback.data.split(":")[1]
    user = get_user(callback.from_user.id)
    emoji = E.BASKETBALL if game == "basketball" else E.DART
    name = "БАСКЕТБОЛ" if game == "basketball" else "ДАРТС"
    desc = "🏀 Попади в корзину!" if game == "basketball" else "🎯 Попади в центр!"
    
    text = f"""{emoji} <b>{name}</b>

{E.MONEY} Баланс: {format_balance(user['coins'])}

{desc}"""
    
    await callback.message.edit_text(text, reply_markup=bet_menu(game), parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data.startswith("bet:basketball:") | F.data.startswith("bet:darts:"))
async def play_sport(callback: CallbackQuery):
    parts = callback.data.split(":")
    game, bet = parts[1], int(parts[2])
    user = get_user(callback.from_user.id)
    
    if user["coins"] < bet:
        await callback.answer(f"{E.CROSS} Недостаточно монет!", show_alert=True)
        return
    
    emoji = "🏀" if game == "basketball" else "🎯"
    
    await callback.message.answer(f"{E.LOADING} Бросаем...")
    dice_msg = await callback.message.answer_dice(emoji=emoji)
    
    user["coins"] -= bet
    user["total_games"] += 1
    user["total_wagered"] += bet
    
    await asyncio.sleep(3)
    
    result = dice_msg.dice.value
    
    if game == "basketball":
        won = result in [4, 5]
        mult = 2.5 if won else 0
    else:
        won = result == 6
        mult = 5.0 if won else 0
    
    if won:
        win = int(bet * mult)
        if check_vip(user):
            win = int(win * 1.5)
        user["coins"] += win
        user["total_wins"] += 1
        user["total_won"] += win
        text = f"""{emoji} <b>Результат: {result}</b>

{E.WIN} ПОПАЛ! x{mult}
{E.MONEY} +{format_balance(win)}
{E.COIN} Баланс: {format_balance(user['coins'])}"""
    else:
        text = f"""{emoji} <b>Результат: {result}</b>

{E.LOSE} Мимо!
{E.MONEY} -{format_balance(bet)}
{E.COIN} Баланс: {format_balance(user['coins'])}"""
    
    save_data()
    await callback.message.answer(text, reply_markup=play_again(game), parse_mode="HTML")
    await callback.answer()


# ========== ПРОФИЛЬ ==========
@dp.callback_query(F.data == "profile")
async def profile(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    wr = (user["total_wins"] / user["total_games"] * 100) if user["total_games"] > 0 else 0
    profit = user["total_won"] - user["total_wagered"]
    
    if check_vip(user):
        vip_text = f"✅ VIP ({get_vip_remaining(user)})"
    else:
        vip_text = "❌ Нет VIP"
    
    text = f"""{E.PROFILE} <b>Профиль</b>

{E.COIN} Баланс: {format_balance(user['coins'])}
{E.CROWN} {vip_text}

🎮 Игр: {user['total_games']}
{E.WIN} Побед: {user['total_wins']}
📊 Винрейт: {wr:.1f}%

💰 Поставлено: {format_balance(user['total_wagered'])}
💎 Выиграно: {format_balance(user['total_won'])}
{'📈' if profit >= 0 else '📉'} Прибыль: {format_balance(profit)}"""
    
    await callback.message.edit_text(text, reply_markup=back_btn(), parse_mode="HTML")
    await callback.answer()


# ========== БОНУСЫ ==========
@dp.callback_query(F.data == "bonuses")
async def bonuses(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    daily = can_claim_daily(user)
    
    text = f"""{E.GIFT} <b>Бонусы</b>

{E.STAR} Ежедневный: {'✅ Доступен!' if daily else '⏳ Уже получен'}
Награда: {format_balance(config.daily_bonus)}

{E.CROWN} VIP: {'+50% к выигрышам' if check_vip(user) else 'Не активен'}"""
    
    await callback.message.edit_text(text, reply_markup=bonuses_menu(daily), parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data == "bonus:daily")
async def daily_bonus(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    
    if not can_claim_daily(user):
        await callback.answer(f"{E.CROSS} Уже получен сегодня!", show_alert=True)
        return
    
    user["coins"] += config.daily_bonus
    user["last_daily"] = datetime.now()
    save_data()
    
    text = f"""{E.GIFT} <b>Бонус получен!</b>

{E.MONEY} +{format_balance(config.daily_bonus)}
{E.COIN} Баланс: {format_balance(user['coins'])}"""
    
    await callback.message.edit_text(text, reply_markup=back_btn("bonuses"), parse_mode="HTML")
    await callback.answer(f"{E.CHECK} Бонус получен!")


# ========== VIP ==========
@dp.callback_query(F.data == "vip:menu")
async def vip_menu_handler(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    
    if check_vip(user):
        vip_status = f"✅ Активен ({get_vip_remaining(user)})"
    else:
        vip_status = "❌ Не активен"
    
    text = f"""👑 <b>VIP СТАТУС</b>

📊 Ваш VIP: {vip_status}
{E.COIN} Баланс: {format_balance(user['coins'])}

🎁 <b>Преимущества VIP:</b>
• +50% к выигрышам
• Приоритетная поддержка
• Эксклюзивные бонусы

💰 <b>Выберите период:</b>"""
    
    await callback.message.edit_text(text, reply_markup=vip_menu(), parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data.startswith("vip:buy:"))
async def buy_vip_period(callback: CallbackQuery):
    user = get_user(callback.from_user.id)
    period = callback.data.split(":")[2]
    
    vip_data = config.vip_prices.get(period)
    if not vip_data:
        await callback.answer(f"{E.CROSS} Ошибка!", show_alert=True)
        return
    
    price = vip_data["price"]
    days = vip_data["days"]
    name = vip_data["name"]
    
    if user["coins"] < price:
        await callback.answer(f"{E.CROSS} Нужно {format_balance(price)} монет!", show_alert=True)
        return
    
    user["coins"] -= price
    add_vip(user, days)
    save_data()
    
    text = f"""👑 <b>VIP АКТИВИРОВАН!</b>

📅 Период: {name}
💰 Списано: {format_balance(price)}
⏳ Осталось: {get_vip_remaining(user)}

🎁 <b>Теперь вы получаете:</b>
• +50% к выигрышам
• Приоритетная поддержка

{E.COIN} Баланс: {format_balance(user['coins'])}"""
    
    await callback.message.edit_text(text, reply_markup=back_btn("bonuses"), parse_mode="HTML")
    await callback.answer(f"👑 VIP на {name}!", show_alert=True)


# ========== МАГАЗИН / ТОП ==========
@dp.callback_query(F.data == "shop")
async def shop(callback: CallbackQuery):
    text = f"""{E.SHOP} <b>Магазин</b>

💳 Пополнение через @CryptoBot

<i>В разработке...</i>"""
    
    await callback.message.edit_text(text, reply_markup=back_btn(), parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data == "top")
async def top(callback: CallbackQuery):
    sorted_users = sorted(users_db.items(), key=lambda x: x[1].get('coins', 0), reverse=True)[:10]
    
    text = f"{E.STATS} <b>Топ-10 игроков</b>\n\n"
    
    for i, (uid, u) in enumerate(sorted_users, 1):
        vip = f"{E.CROWN} " if u.get('is_vip') else ""
        medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
        text += f"{medal} {vip}{format_balance(u.get('coins', 0))}\n"
    
    await callback.message.edit_text(text, reply_markup=back_btn(), parse_mode="HTML")
    await callback.answer()


@dp.callback_query(F.data == "noop")
async def noop(callback: CallbackQuery):
    await callback.answer()


async def main():
    logger.info("🎰 CASINO BOT STARTED")
    logger.info(f"💾 Загружено пользователей: {len(users_db)}")
    me = await bot.get_me()
    logger.info(f"Bot: @{me.username}")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())