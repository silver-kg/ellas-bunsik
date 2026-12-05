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
        self.customer = Customer(now)
        # 처음 상태 - [첫 손님, 빈 자리, 빈 자리]
        self.customers = [self.customer, None, None]
        self.next_customer_at = now + CUSTOMER_ARRIVAL_INTERVAL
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

    # 손님 자리 갱신
    def update_customers(self, now):
        for index, customer in enumerate(self.customers):
            # 손님 있음 && 손님 대기 시간 끝 => 자리 떠남
            if customer is not None and customer.remaining_time(now) == 0:
                customer.status = "left"
                self.customer[index] = None

            # 다음 손님 - 저장된 next_customer_at 의 값을 읽고 처리
            if now < self.next_customer_at:
                return

            # 빈자리 채우기
            for index, customer in enumerate(self.customer):
                if customer is None:
                    self.customer[index] = Customer(now)
                    self.next_customer_at = now + CUSTOMER_ARRIVAL_INTERVAL
                    return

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