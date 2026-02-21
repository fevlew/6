from aiogram.types import InlineKeyboardMarkup as IKM, InlineKeyboardButton as IKB
from aiogram.utils.keyboard import InlineKeyboardBuilder
from static.emoji import E
from app.config import config


def main_menu(balance: int) -> IKM:
    b = InlineKeyboardBuilder()
    b.row(IKB(text=f"{E.SLOT} Слоты", callback_data="game:slots"), IKB(text=f"{E.DICE} Кубик", callback_data="game:dice"))
    b.row(IKB(text=f"{E.ROULETTE} Рулетка", callback_data="game:roulette"), IKB(text=f"{E.ROCKET} Краш", callback_data="game:crash"))
    b.row(IKB(text=f"{E.BASKETBALL} Баскетбол", callback_data="game:basketball"), IKB(text=f"{E.DART} Дартс", callback_data="game:darts"))
    b.row(IKB(text=f"{E.SHOP} Магазин", callback_data="shop"), IKB(text=f"{E.GIFT} Бонусы", callback_data="bonuses"))
    b.row(IKB(text=f"{E.PROFILE} Профиль", callback_data="profile"), IKB(text=f"{E.STATS} Топ", callback_data="top"))
    return b.as_markup()


def dice_menu() -> IKM:
    b = InlineKeyboardBuilder()
    b.row(IKB(text=f"{E.HUNDRED} Точное (x5.5)", callback_data="dice:exact"))
    b.row(IKB(text=f"{E.CHART_UP} Больше", callback_data="dice:more"), IKB(text=f"{E.CHART_DOWN} Меньше", callback_data="dice:less"))
    b.row(IKB(text="2️⃣4️⃣6️⃣ Чёт (x1.9)", callback_data="dice:even"), IKB(text="1️⃣3️⃣5️⃣ Нечёт (x1.9)", callback_data="dice:odd"))
    b.row(IKB(text=f"{E.BACK} Назад", callback_data="menu"))
    return b.as_markup()


def dice_numbers(bet_type: str) -> IKM:
    b = InlineKeyboardBuilder()
    for i in range(1, 7):
        b.add(IKB(text=str(i), callback_data=f"dice_num:{bet_type}:{i}"))
    b.adjust(3)
    b.row(IKB(text=f"{E.BACK} Назад", callback_data="game:dice"))
    return b.as_markup()


def bet_menu(game: str) -> IKM:
    b = InlineKeyboardBuilder()
    for a in [100, 500, 1000]:
        b.add(IKB(text=f"{E.COIN} {a}", callback_data=f"bet:{game}:{a}"))
    b.adjust(3)
    for a in [5000, 10000, 50000]:
        b.add(IKB(text=f"💰 {a//1000}K", callback_data=f"bet:{game}:{a}"))
    b.adjust(3)
    for a in [100000, 500000, 1000000]:
        b.add(IKB(text=f"💎 {a//1000}K", callback_data=f"bet:{game}:{a}"))
    b.adjust(3)
    b.row(IKB(text=f"{E.BACK} Назад", callback_data="menu"))
    return b.as_markup()


def roulette_menu() -> IKM:
    b = InlineKeyboardBuilder()
    b.row(IKB(text="🔢 Число (x35)", callback_data="roulette:number"))
    b.row(IKB(text="🔴 Красное", callback_data="roulette:red"), IKB(text="⚫ Чёрное", callback_data="roulette:black"))
    b.row(IKB(text="2️⃣ Чётное", callback_data="roulette:even"), IKB(text="1️⃣ Нечётное", callback_data="roulette:odd"))
    b.row(IKB(text="🔽 1-18", callback_data="roulette:low"), IKB(text="🔼 19-36", callback_data="roulette:high"))
    b.row(IKB(text=f"{E.BACK} Назад", callback_data="menu"))
    return b.as_markup()


def roulette_numbers() -> IKM:
    b = InlineKeyboardBuilder()
    for i in range(0, 37):
        b.add(IKB(text=str(i), callback_data=f"roulette_num:{i}"))
    b.adjust(6)
    b.row(IKB(text=f"{E.BACK} Назад", callback_data="game:roulette"))
    return b.as_markup()


def crash_menu() -> IKM:
    b = InlineKeyboardBuilder()
    for m in [1.5, 2.0, 3.0, 5.0, 10.0]:
        b.add(IKB(text=f"x{m}", callback_data=f"crash:{m}"))
    b.adjust(3)
    b.row(IKB(text=f"{E.BACK} Назад", callback_data="menu"))
    return b.as_markup()


def bonuses_menu(can_daily: bool) -> IKM:
    b = InlineKeyboardBuilder()
    if can_daily:
        b.row(IKB(text=f"{E.GIFT} Ежедневный бонус", callback_data="bonus:daily"))
    else:
        b.row(IKB(text=f"{E.LOADING} Уже получен", callback_data="noop"))
    b.row(IKB(text=f"{E.CROWN} Купить VIP", callback_data="vip:menu"))
    b.row(IKB(text=f"{E.BACK} Назад", callback_data="menu"))
    return b.as_markup()


def vip_menu() -> IKM:
    b = InlineKeyboardBuilder()
    prices = config.vip_prices
    
    b.row(IKB(text=f"📅 1 день — {_fmt_price(prices['1_day']['price'])}", callback_data="vip:buy:1_day"))
    b.row(IKB(text=f"📆 1 неделя — {_fmt_price(prices['1_week']['price'])}", callback_data="vip:buy:1_week"))
    b.row(IKB(text=f"🗓 1 месяц — {_fmt_price(prices['1_month']['price'])}", callback_data="vip:buy:1_month"))
    b.row(IKB(text=f"📅 6 месяцев — {_fmt_price(prices['6_months']['price'])}", callback_data="vip:buy:6_months"))
    b.row(IKB(text=f"🎄 1 год — {_fmt_price(prices['1_year']['price'])}", callback_data="vip:buy:1_year"))
    b.row(IKB(text=f"♾️ НАВСЕГДА — {_fmt_price(prices['forever']['price'])}", callback_data="vip:buy:forever"))
    b.row(IKB(text=f"{E.BACK} Назад", callback_data="bonuses"))
    return b.as_markup()


def _fmt_price(price: int) -> str:
    if price >= 1_000_000:
        return f"{price // 1_000_000}M 🪙"
    elif price >= 1_000:
        return f"{price // 1_000}K 🪙"
    return f"{price} 🪙"


def back_btn(to: str = "menu") -> IKM:
    return IKM(inline_keyboard=[[IKB(text=f"{E.BACK} Назад", callback_data=to)]])


def play_again(game: str) -> IKM:
    b = InlineKeyboardBuilder()
    b.row(IKB(text=f"{E.ROCKET} Ещё!", callback_data=f"game:{game}"), IKB(text=f"{E.HOME} Меню", callback_data="menu"))
    return b.as_markup()


# ========== АДМИН ==========
def admin_menu() -> IKM:
    b = InlineKeyboardBuilder()
    b.row(IKB(text="💰 Монеты", callback_data="admin:coins"), IKB(text="❌ Баны", callback_data="admin:bans"))
    b.row(IKB(text="👑 VIP", callback_data="admin:vip"), IKB(text="📊 Стата", callback_data="admin:stats"))
    b.row(IKB(text="🚀 Рассылка", callback_data="admin:broadcast"))
    return b.as_markup()


def admin_coins() -> IKM:
    b = InlineKeyboardBuilder()
    b.row(IKB(text="💰 Выдать", callback_data="admin:give"))
    b.row(IKB(text="💸 Забрать", callback_data="admin:take"))
    b.row(IKB(text=f"{E.BACK} Назад", callback_data="admin:menu"))
    return b.as_markup()


def admin_vip_menu() -> IKM:
    b = InlineKeyboardBuilder()
    b.row(IKB(text="👑 Выдать VIP", callback_data="admin:vip_give"))
    b.row(IKB(text="❌ Забрать VIP", callback_data="admin:vip_take"))
    b.row(IKB(text=f"{E.BACK} Назад", callback_data="admin:menu"))
    return b.as_markup()


def admin_bans_menu() -> IKM:
    b = InlineKeyboardBuilder()
    b.row(IKB(text="🔨 Забанить", callback_data="admin:ban"))
    b.row(IKB(text="✅ Разбанить", callback_data="admin:unban"))
    b.row(IKB(text=f"{E.BACK} Назад", callback_data="admin:menu"))
    return b.as_markup()


def admin_back() -> IKM:
    return IKM(inline_keyboard=[[IKB(text=f"{E.BACK} Админка", callback_data="admin:menu")]])