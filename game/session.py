from .pot import Pot
from .customer import Customer

BASIC_RAMEN_PRICE = 3000
DISCARD_COST = 500
# 손님 등장 간격
CUSTOMER_ARRIVAL_INTERVAL = 6.0

class GameSession:
    # 초기화
    def __init__(self, now):
        self.pots = [Pot() for _ in range(3)]
        # 처음 상태 - [첫 손님, 빈 자리, 빈 자리]
        self.customers = [Customer(now), None, None]
        
        # 손님 처음 도착 시각
        self.next_arrival_at = [
            now + index * CUSTOMER_ARRIVAL_INTERVAL
            for index in range(len(self.customers))
        ]
        self.sales = 0

    # 남은 손님 유무
    @property
    def order_pending(self):
        # 손님이 한 명이라도 있으면 -> True
        return any(customer is not None for customer in self.customers)

    def update(self, now):
        for index, customer in enumerate(self.customers):
            # 빈 자리일 경우
            if customer is None:
                if now >= self.next_arrival_at[index]:
                    self.customers[index] = Customer(now)

            # 대기 시간 초과
            elif customer.remaining_time(now) == 0:
                customer.status = "left"
                self.customers[index] = None
                self.next_arrival_at[index] = now + CUSTOMER_ARRIVAL_INTERVAL

    # 주문 확인
    def serve(self, now, pot_index, customer_index, customer):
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

        self.sales += BASIC_RAMEN_PRICE
        self.pots[pot_index] = Pot()    # 냄비 초기화
        return True

    # 냄비 비우기
    def discard_pot(self, now, pot_index):
        # 주문이 끝난 경우
        if not self.order_pending:
            return False
        # 냄비가 비어있는 경우
        if self.pots[pot_index].state(now) == "empty":
            return False

        self.pots[pot_index] = Pot()    # 초기화
        self.sales -= DISCARD_COST      # 매출 차감
        return True