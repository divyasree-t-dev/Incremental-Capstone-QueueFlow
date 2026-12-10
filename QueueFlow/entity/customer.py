class Customer:
    VALID_TIERS = {"Standard", "Premium", "VIP"}

    def __init__(
        self,
        customer_id=None,
        first_name="",
        last_name="",
        tier="Standard"
    ):
        self.customer_id = customer_id
        self.first_name = first_name
        self.last_name = last_name
        self.tier = tier

    @property
    def tier(self):
        return self._tier

    @tier.setter
    def tier(self, value):
        if value not in self.VALID_TIERS:
            raise ValueError("Invalid customer tier")
        self._tier = value

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def __str__(self):
        return (
            f"Customer(ID={self.customer_id}, "
            f"Name={self.full_name}, Tier={self._tier})"
        )
