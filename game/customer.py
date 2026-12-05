from random import choice

# 라면 메뉴
RAMEN_ORDERS = (
    ("기본 라면", frozenset()),
    ("계란 라면", frozenset({"계란"})),
    ("치즈 라면", frozenset({"치즈"})),
    ("계란치즈 라면", frozenset({"계란", "치즈"})),
)

class Customer:
    # 초기화
    def __init__(self, arrived_at, patience_seconds=30, order = None):
        self.arrived_at = arrived_at
        self.patience_seconds = patience_seconds
        self.status = "waiting"
        self.order_name, self.order_toppings = (
            choice(RAMEN_ORDERS) if order is None else order
        )

    # 손님의 남은 인내심
    def remaining_time(self, now):
        elapsed = now - self.arrived_at
        return max(0, self.patience_seconds - elapsed)