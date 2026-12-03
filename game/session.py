from .pot import Pot
from .customer import Customer

BASIC_RAMEN_PRICE = 3000
DISCARD_COST = 500

class GameSession:
    # 초기화
    def __init__(self, now):
        self.pots = [Pot() for _ in range(3)]
        self.customer = Customer(now)
        self.sales = 0

    # 손님 상태
    @property
    def order_pending(self):
        return self.customer.status == "waiting"

    def update(self, now):
        if self.order_pending and self.customer.remaining_time(now) == 0:
            self.customer.status = "left"

    # 주문 확인
    def serve(self, now, pot_index):
        self.update(now)

        # 대기 주문 X
        if not self.order_pending:
            return False
        
        # 대기 주문 O, 상태가 "ready"가 아닐 경우
        if self.pots[pot_index].state(now) != "ready":
            return False

        # 대기 주문 O, 상태 "ready"인 경우
        self.customer.status = "served"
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