import random
from dataclasses import dataclass
from enum import Enum


# ========== DICE ==========
class DiceBetType(Enum):
    EXACT = "exact"
    MORE_THAN = "more"
    LESS_THAN = "less"
    EVEN = "even"
    ODD = "odd"


class DiceGame:
    @staticmethod
    def calculate_multiplier(bet_type: DiceBetType, value: int) -> float:
        if bet_type == DiceBetType.EXACT:
            return 5.5
        elif bet_type in [DiceBetType.EVEN, DiceBetType.ODD]:
            return 1.9
        elif bet_type == DiceBetType.MORE_THAN:
            chances = (6 - value) / 6
            return round(0.95 / chances, 2) if chances > 0 else 0
        elif bet_type == DiceBetType.LESS_THAN:
            chances = (value - 1) / 6
            return round(0.95 / chances, 2) if chances > 0 else 0
        return 0.0
    
    @staticmethod
    def check_win(result: int, bet_type: DiceBetType, value: int) -> bool:
        if bet_type == DiceBetType.EXACT:
            return result == value
        elif bet_type == DiceBetType.EVEN:
            return result % 2 == 0
        elif bet_type == DiceBetType.ODD:
            return result % 2 == 1
        elif bet_type == DiceBetType.MORE_THAN:
            return result > value
        elif bet_type == DiceBetType.LESS_THAN:
            return result < value
        return False


# ========== SLOTS (TELEGRAM СТИКЕР) ==========
@dataclass
class SlotResult:
    symbols: tuple
    won: bool
    multiplier: float
    win_amount: int
    is_jackpot: bool
    description: str


class SlotsGame:
    """
    🎰 Декодирование Telegram слот-машины
    Telegram возвращает число 1-64
    """
    
    TELEGRAM_SYMBOLS = ["🎰", "🍇", "🍋", "7️⃣"]
    
    PAYOUTS = {
        ("7️⃣", "7️⃣", "7️⃣"): 50.0,
        ("🎰", "🎰", "🎰"): 25.0,
        ("🍇", "🍇", "🍇"): 10.0,
        ("🍋", "🍋", "🍋"): 5.0,
    }
    
    @staticmethod
    def decode_telegram_dice(value: int) -> tuple:
        value -= 1
        reel1 = value % 4
        reel2 = (value // 4) % 4
        reel3 = (value // 16) % 4
        
        symbols = SlotsGame.TELEGRAM_SYMBOLS
        return (symbols[reel1], symbols[reel2], symbols[reel3])
    
    @staticmethod
    def check_result(dice_value: int, bet: int) -> SlotResult:
        symbols = SlotsGame.decode_telegram_dice(dice_value)
        s1, s2, s3 = symbols
        
        if s1 == s2 == s3:
            multiplier = SlotsGame.PAYOUTS.get(symbols, 5.0)
            win_amount = int(bet * multiplier)
            is_jackpot = symbols == ("7️⃣", "7️⃣", "7️⃣")
            
            if is_jackpot:
                desc = "🔥🔥🔥 ДЖЕКПОТ!!! 🔥🔥🔥"
            elif symbols == ("🎰", "🎰", "🎰"):
                desc = "🎰 ТРИ BAR! 🎰"
            elif symbols == ("🍇", "🍇", "🍇"):
                desc = "🍇 ТРИ ВИНОГРАДА! 🍇"
            else:
                desc = "🍋 ТРИ ЛИМОНА! 🍋"
            
            return SlotResult(symbols, True, multiplier, win_amount, is_jackpot, desc)
        
        if s1 == s2 or s2 == s3 or s1 == s3:
            if s1 == s2:
                match = s1
            elif s2 == s3:
                match = s2
            else:
                match = s1
            
            if match == "7️⃣":
                multiplier = 3.0
                win_amount = int(bet * multiplier)
                return SlotResult(symbols, True, multiplier, win_amount, False, "✨ Две семёрки!")
            elif match == "🎰":
                multiplier = 2.0
                win_amount = int(bet * multiplier)
                return SlotResult(symbols, True, multiplier, win_amount, False, "✨ Два BAR!")
        
        return SlotResult(symbols, False, 0.0, 0, False, "😢 Не повезло...")


# ========== ROULETTE ==========
class RouletteBetType(Enum):
    NUMBER = "number"
    RED = "red"
    BLACK = "black"
    EVEN = "even"
    ODD = "odd"
    LOW = "low"
    HIGH = "high"


@dataclass
class RouletteResult:
    number: int
    won: bool
    multiplier: float
    win_amount: int
    description: str


class RouletteGame:
    RED = [1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36]
    PAYOUTS = {
        RouletteBetType.NUMBER: 35.0,
        RouletteBetType.RED: 1.9,
        RouletteBetType.BLACK: 1.9,
        RouletteBetType.EVEN: 1.9,
        RouletteBetType.ODD: 1.9,
        RouletteBetType.LOW: 1.9,
        RouletteBetType.HIGH: 1.9,
    }
    
    @staticmethod
    def spin(bet: int, bet_type: RouletteBetType, bet_value) -> RouletteResult:
        result = random.randint(0, 36)
        won = False
        if bet_type == RouletteBetType.NUMBER:
            won = result == bet_value
        elif bet_type == RouletteBetType.RED:
            won = result in RouletteGame.RED
        elif bet_type == RouletteBetType.BLACK:
            won = result not in RouletteGame.RED and result != 0
        elif bet_type == RouletteBetType.EVEN:
            won = result % 2 == 0 and result != 0
        elif bet_type == RouletteBetType.ODD:
            won = result % 2 == 1
        elif bet_type == RouletteBetType.LOW:
            won = 1 <= result <= 18
        elif bet_type == RouletteBetType.HIGH:
            won = 19 <= result <= 36
        mult = RouletteGame.PAYOUTS[bet_type] if won else 0
        win = int(bet * mult) if won else 0
        color = "🔴" if result in RouletteGame.RED else ("⚫" if result != 0 else "🟢")
        return RouletteResult(result, won, mult, win, f"{color} {result}")


# ========== CRASH ==========
@dataclass
class CrashResult:
    multiplier: float
    won: bool
    win_amount: int
    crashed: bool


class CrashGame:
    @staticmethod
    def generate_multiplier() -> float:
        r = random.random()
        if r < 0.5:
            return round(1.0 + random.random(), 2)
        elif r < 0.8:
            return round(2.0 + random.random() * 3, 2)
        elif r < 0.95:
            return round(5.0 + random.random() * 5, 2)
        return round(10.0 + random.random() * 40, 2)
    
    @staticmethod
    def play(bet: int, cashout_at: float) -> CrashResult:
        crash = CrashGame.generate_multiplier()
        if cashout_at <= crash:
            return CrashResult(crash, True, int(bet * cashout_at), False)
        return CrashResult(crash, False, 0, True)