from .pot import Pot
from random import choices
from .customer import Customer, RAMEN_ORDERS

BASIC_RAMEN_PRICE = 3000
TOPPING_PRICE = 500
DISCARD_COST = 500
CUSTOMER_ARRIVAL_INTERVAL = 6.0     # 손님 등장 간격
SHOP_DURATION = 90.0

# 난이도
DIFFICULTY_SETTINGS = {
    "쉬움": (45, (80, 15, 5, 1)),
    "보통": (30, (25, 25, 25, 25)),
    "어려움": (24, (10, 20, 20, 50)),
}

class GameSession:
    # 초기화
    def __init__(self, now, difficulty = "보통"):
        self.difficulty = difficulty
        self.started_at = now
        self.pots = [self.create_pot() for _ in range(3)]
        # 처음 상태 - [첫 손님, 빈 자리, 빈 자리]
        self.customers = [self.create_customer(now), None, None]
        
        # 손님 처음 도착 시각
        self.next_arrival_at = [
            now + index * CUSTOMER_ARRIVAL_INTERVAL
            for index in range(len(self.customers))
        ]
        self.sales = 0

        self.served_count = 0
        self.left_count = 0
        self.discarded_count = 0

    def create_pot(self):
        if self.difficulty == "쉬움":
            return Pot(cook_seconds=9, burn_seconds=24)
        return Pot()
    
    def create_customer(self, now):
        patience, order_weights = DIFFICULTY_SETTINGS[self.difficulty]
        order = choices(RAMEN_ORDERS, weights=order_weights, k=1)[0]
        return Customer(now, patience_seconds=patience, order=order)
    
    # 남은 손님 유무
    @property
    def order_pending(self):
        # 손님이 한 명이라도 있으면 -> True
        return any(customer is not None for customer in self.customers)
    
    # 남은 운영 시간 계산
    def remaining_time(self, now):
        elapsed = now - self.started_at
        return max(0.0, SHOP_DURATION - elapsed)
    
    # 운영 종료
    def is_finished(self, now):
        return self.remaining_time(now) == 0

    def update(self, now):
        if self.is_finished(now):
            return
        
        for index, customer in enumerate(self.customers):
            # 빈 자리일 경우
            if customer is None:
                if now >= self.next_arrival_at[index]:
                    self.customers[index] = self.create_customer(now)

            # 대기 시간 초과
            elif customer.remaining_time(now) == 0:
                customer.status = "left"
                self.left_count += 1
                
                self.customers[index] = None
                self.next_arrival_at[index] = now + CUSTOMER_ARRIVAL_INTERVAL

    # 주문 확인
    def serve(self, now, pot_index, customer_index, customer):
        if self.is_finished(now):
            return False
        
        self.update(now)

        # 대기 주문 X
        if customer is None or self.customers[customer_index] is not customer:
            return False

        pot = self.pots[pot_index]
        # 대기 주문 O, 상태가 "ready"가 아닐 경우
        if pot.state(now) != "ready":
            return False
        if pot.toppings != customer.order_toppings:
            return False
        # 대기 주문 O, 상태 "ready"인 경우
        customer.status = "served"
        # 서빙 완료 -> 자리 비우기, 6초 후 new 손님
        self.customers[customer_index] = None
        self.next_arrival_at[customer_index] = now + CUSTOMER_ARRIVAL_INTERVAL

        payment= BASIC_RAMEN_PRICE + TOPPING_PRICE * len(customer.order_toppings)
        self.sales += payment
        self.served_count += 1

        self.pots[pot_index] = self.create_pot()    # 냄비 초기화
        return True

    # 냄비 비우기
    def discard_pot(self, now, pot_index):
        if self.is_finished(now):
            return False
        
        # 주문이 끝난 경우
        if not self.order_pending:
            return False
        # 냄비가 비어있는 경우
        if self.pots[pot_index].state(now) == "empty":
            return False

        self.pots[pot_index] = self.create_pot()    # 초기화
        self.sales -= DISCARD_COST      # 매출 차감
        self.discarded_count += 1
        return True