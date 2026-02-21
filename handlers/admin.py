from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from app.config import config
from static.emoji import E
from keyboards.inline import admin_menu, admin_coins, admin_back, admin_vip_menu, admin_bans_menu
from database.storage import users_db, get_user, format_balance, save_data, add_vip

router = Router()


class AdminStates(StatesGroup):
    waiting_user_id = State()
    waiting_amount = State()
    waiting_broadcast = State()
    waiting_vip_days = State()


def is_admin(user_id: int) -> bool:
    return user_id in config.admin_ids


# ========== ГЛАВНОЕ МЕНЮ ==========
@router.message(Command("admin"))
async def cmd_admin(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer(f"{E.CROSS} Нет доступа!")
        return
    
    total = len(users_db)
    coins = sum(u.get('coins', 0) for u in users_db.values())
    games = sum(u.get('total_games', 0) for u in users_db.values())
    vips = sum(1 for u in users_db.values() if u.get('is_vip'))
    banned = sum(1 for u in users_db.values() if u.get('is_banned'))
    
    text = f"""👑 <b>АДМИН-ПАНЕЛЬ</b>

👥 Пользователей: {total}
🪙 Всего монет: {format_balance(coins)}
🎮 Всего игр: {games}
👑 VIP: {vips}
🔨 Забанено: {banned}"""
    
    await message.answer(text, reply_markup=admin_menu(), parse_mode="HTML")


@router.callback_query(F.data == "admin:menu")
async def admin_menu_cb(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer(f"{E.CROSS} Нет доступа!", show_alert=True)
        return
    
    total = len(users_db)
    coins = sum(u.get('coins', 0) for u in users_db.values())
    games = sum(u.get('total_games', 0) for u in users_db.values())
    vips = sum(1 for u in users_db.values() if u.get('is_vip'))
    banned = sum(1 for u in users_db.values() if u.get('is_banned'))
    
    text = f"""👑 <b>АДМИН-ПАНЕЛЬ</b>

👥 Пользователей: {total}
🪙 Всего монет: {format_balance(coins)}
🎮 Всего игр: {games}
👑 VIP: {vips}
🔨 Забанено: {banned}"""
    
    await callback.message.edit_text(text, reply_markup=admin_menu(), parse_mode="HTML")
    await callback.answer()


# ========== МОНЕТЫ ==========
@router.callback_query(F.data == "admin:coins")
async def admin_coins_cb(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer(f"{E.CROSS} Нет доступа!", show_alert=True)
        return
    await callback.message.edit_text("💰 <b>Управление монетами</b>\n\nВыберите действие:", reply_markup=admin_coins(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "admin:give")
async def admin_give_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer(f"{E.CROSS} Нет доступа!", show_alert=True)
        return
    await state.set_state(AdminStates.waiting_user_id)
    await state.update_data(action="give")
    await callback.message.edit_text("💰 <b>Выдача монет</b>\n\nОтправьте ID пользователя:", parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "admin:take")
async def admin_take_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer(f"{E.CROSS} Нет доступа!", show_alert=True)
        return
    await state.set_state(AdminStates.waiting_user_id)
    await state.update_data(action="take")
    await callback.message.edit_text("💸 <b>Списание монет</b>\n\nОтправьте ID пользователя:", parse_mode="HTML")
    await callback.answer()


# ========== VIP ==========
@router.callback_query(F.data == "admin:vip")
async def admin_vip_cb(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer(f"{E.CROSS} Нет доступа!", show_alert=True)
        return
    await callback.message.edit_text("👑 <b>Управление VIP</b>\n\nВыберите действие:", reply_markup=admin_vip_menu(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "admin:vip_give")
async def admin_vip_give_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer(f"{E.CROSS} Нет доступа!", show_alert=True)
        return
    await state.set_state(AdminStates.waiting_user_id)
    await state.update_data(action="vip_give")
    await callback.message.edit_text("👑 <b>Выдача VIP</b>\n\nОтправьте ID пользователя:", parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "admin:vip_take")
async def admin_vip_take_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer(f"{E.CROSS} Нет доступа!", show_alert=True)
        return
    await state.set_state(AdminStates.waiting_user_id)
    await state.update_data(action="vip_take")
    await callback.message.edit_text("❌ <b>Забрать VIP</b>\n\nОтправьте ID пользователя:", parse_mode="HTML")
    await callback.answer()


# ========== БАНЫ ==========
@router.callback_query(F.data == "admin:bans")
async def admin_bans_cb(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer(f"{E.CROSS} Нет доступа!", show_alert=True)
        return
    await callback.message.edit_text("🔨 <b>Управление банами</b>\n\nВыберите действие:", reply_markup=admin_bans_menu(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "admin:ban")
async def admin_ban_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer(f"{E.CROSS} Нет доступа!", show_alert=True)
        return
    await state.set_state(AdminStates.waiting_user_id)
    await state.update_data(action="ban")
    await callback.message.edit_text("🔨 <b>Бан пользователя</b>\n\nОтправьте ID пользователя:", parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "admin:unban")
async def admin_unban_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer(f"{E.CROSS} Нет доступа!", show_alert=True)
        return
    await state.set_state(AdminStates.waiting_user_id)
    await state.update_data(action="unban")
    await callback.message.edit_text("✅ <b>Разбан пользователя</b>\n\nОтправьте ID пользователя:", parse_mode="HTML")
    await callback.answer()


# ========== СТАТИСТИКА ==========
@router.callback_query(F.data == "admin:stats")
async def admin_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer(f"{E.CROSS} Нет доступа!", show_alert=True)
        return
    
    total = len(users_db)
    coins = sum(u.get('coins', 0) for u in users_db.values())
    games = sum(u.get('total_games', 0) for u in users_db.values())
    wagered = sum(u.get('total_wagered', 0) for u in users_db.values())
    won = sum(u.get('total_won', 0) for u in users_db.values())
    profit = wagered - won
    vips = sum(1 for u in users_db.values() if u.get('is_vip'))
    
    top5 = sorted(users_db.items(), key=lambda x: x[1].get('coins', 0), reverse=True)[:5]
    top_text = ""
    for i, (uid, u) in enumerate(top5, 1):
        vip = "👑 " if u.get('is_vip') else ""
        top_text += f"{i}. {vip}ID:{uid} — {format_balance(u.get('coins', 0))}\n"
    
    text = f"""📊 <b>СТАТИСТИКА</b>

👥 Пользователей: {total}
🪙 Монет в игре: {format_balance(coins)}
🎮 Всего игр: {games}
👑 VIP юзеров: {vips}

💰 Поставлено: {format_balance(wagered)}
💎 Выиграно: {format_balance(won)}
📈 Профит казино: {format_balance(profit)}

🏆 <b>Топ-5:</b>
{top_text}"""
    
    await callback.message.edit_text(text, reply_markup=admin_back(), parse_mode="HTML")
    await callback.answer()


# ========== РАССЫЛКА ==========
@router.callback_query(F.data == "admin:broadcast")
async def admin_broadcast_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer(f"{E.CROSS} Нет доступа!", show_alert=True)
        return
    await state.set_state(AdminStates.waiting_broadcast)
    await callback.message.edit_text(f"🚀 <b>Рассылка</b>\n\n👥 Получателей: {len(users_db)}\n\nОтправьте текст для рассылки:", parse_mode="HTML")
    await callback.answer()


# ========== ОБРАБОТКА ВВОДА ==========
@router.message(AdminStates.waiting_user_id)
async def admin_user_id_input(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    
    try:
        user_id = int(message.text.strip())
    except:
        await message.answer(f"{E.CROSS} Неверный ID! Отправьте число.")
        return
    
    data = await state.get_data()
    action = data.get("action")
    user = get_user(user_id)
    
    await state.update_data(user_id=user_id)
    
    if action in ["give", "take"]:
        await state.set_state(AdminStates.waiting_amount)
        act = "выдать" if action == "give" else "списать"
        await message.answer(f"✅ Пользователь найден!\n\n🆔 ID: {user_id}\n🪙 Баланс: {format_balance(user['coins'])}\n👑 VIP: {'Да' if user.get('is_vip') else 'Нет'}\n\nСколько монет {act}?")
    
    elif action == "vip_give":
        await state.set_state(AdminStates.waiting_vip_days)
        await message.answer(f"✅ Пользователь найден!\n\n🆔 ID: {user_id}\n👑 VIP: {'Да' if user.get('is_vip') else 'Нет'}\n\nНа сколько дней выдать VIP? (введите число)")
    
    elif action == "vip_take":
        user["is_vip"] = False
        user["vip_until"] = None
        save_data()
        await state.clear()
        await message.answer(f"✅ VIP забран у пользователя {user_id}!", reply_markup=admin_back())
    
    elif action == "ban":
        user["is_banned"] = True
        save_data()
        await state.clear()
        await message.answer(f"🔨 Пользователь {user_id} забанен!", reply_markup=admin_back())
    
    elif action == "unban":
        user["is_banned"] = False
        save_data()
        await state.clear()
        await message.answer(f"✅ Пользователь {user_id} разбанен!", reply_markup=admin_back())


@router.message(AdminStates.waiting_amount)
async def admin_amount_input(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    
    try:
        amount = int(message.text.strip())
        if amount <= 0:
            raise ValueError
    except:
        await message.answer(f"{E.CROSS} Неверная сумма! Введите положительное число.")
        return
    
    data = await state.get_data()
    user_id = data['user_id']
    action = data['action']
    user = get_user(user_id)
    
    old = user['coins']
    
    if action == "give":
        user['coins'] += amount
        act_text = "💰 Выдано"
    else:
        user['coins'] = max(0, user['coins'] - amount)
        act_text = "💸 Списано"
    
    new = user['coins']
    save_data()
    
    await message.answer(f"""✅ <b>Готово!</b>

{act_text}: {format_balance(amount)}
🆔 Пользователь: {user_id}

Было: {format_balance(old)}
Стало: {format_balance(new)}""", reply_markup=admin_back(), parse_mode="HTML")
    
    await state.clear()


@router.message(AdminStates.waiting_vip_days)
async def admin_vip_days_input(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    
    try:
        days = int(message.text.strip())
        if days <= 0:
            raise ValueError
    except:
        await message.answer(f"{E.CROSS} Неверное количество дней!")
        return
    
    data = await state.get_data()
    user_id = data['user_id']
    user = get_user(user_id)
    
    add_vip(user, days)
    
    await message.answer(f"""✅ <b>VIP выдан!</b>

🆔 Пользователь: {user_id}
👑 VIP на: {days} дней""", reply_markup=admin_back(), parse_mode="HTML")
    
    await state.clear()


@router.message(AdminStates.waiting_broadcast)
async def admin_broadcast_send(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    
    import asyncio
    from main import bot
    
    text = message.text
    success = 0
    failed = 0
    
    status_msg = await message.answer("🚀 Начинаю рассылку...")
    
    for uid in list(users_db.keys()):
        try:
            await bot.send_message(uid, text, parse_mode="HTML")
            success += 1
        except:
            failed += 1
        await asyncio.sleep(0.05)
    
    await status_msg.edit_text(f"""✅ <b>Рассылка завершена!</b>

✅ Отправлено: {success}
❌ Ошибок: {failed}""", parse_mode="HTML")
    
    await state.clear()


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    await message.answer(f"{E.CHECK} Отменено", reply_markup=admin_menu())