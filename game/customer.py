class Customer:
    # 초기화
    def __init__(self, arrived_at, patience_seconds=30):
        self.arrived_at = arrived_at
        self.patience_seconds = patience_seconds
        self.status = "waiting"

    # 손님의 남은 인내심
    def remaining_time(self, now):
        elapsed = now - self.arrived_at
        return max(0, self.patience_seconds - elapsed)