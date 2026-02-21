from dataclasses import dataclass, field

@dataclass
class Config:
    token: str = "8572545268:AAHWNybSDi__LxxBZ2JPuZgzOhEWK9fsbZA"
    admin_ids: list[int] = field(default_factory=lambda: [5963673317])
    cryptobot_token: str = "534867:AAtCAOQfdiEYBvSKLJw2jcb2wfMKtFW70fR"
    welcome_bonus: int = 5000
    daily_bonus: int = 1000
    
    # 👑 VIP ЦЕНЫ
    vip_prices: dict = field(default_factory=lambda: {
        "1_day": {"price": 100_000, "days": 1, "name": "1 день"},
        "1_week": {"price": 1_000_000, "days": 7, "name": "1 неделя"},
        "1_month": {"price": 3_000_000, "days": 30, "name": "1 месяц"},
        "6_months": {"price": 5_000_000, "days": 180, "name": "6 месяцев"},
        "1_year": {"price": 7_000_000, "days": 365, "name": "1 год"},
        "forever": {"price": 10_000_000, "days": 99999, "name": "Навсегда"},
    })

config = Config()