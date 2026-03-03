class DyeRupeeToken:
    def __init__(self, token_id, amount, owner):
        self.token_id = token_id
        self.amount = amount
        self.owner = owner
        self.history = []
        self.status = "CLEAN"
        self.confidence = 0.0
    
    def add_movement(self, ts, from_acc, to_acc, channel):
        self.history.append((ts, from_acc, to_acc, channel))
        
        if len(self.history) >= 4:
            time_diff = (self.history[-1][0] - self.history[-2][0]).total_seconds() / 60
            if time_diff < 5 and len(set([h[1] for h in self.history[-4:]])) > 3:
                self.status = "FROZEN"
                self.confidence = 0.92
                return True
        return False
    
    def get_report(self):
        return f"Token {self.token_id} | Status: {self.status} | Confidence: {self.confidence:.0%}"