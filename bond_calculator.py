class bond_calc:
    MAX_TERM = 100  # years, keeps the powers within floating-point range

    def __init__(self, start_year: int, end_year: int, price_of_bond: float,
                 coupon: float, principal: float):
        if end_year <= start_year:
            raise ValueError("End year must be after start year")
        if end_year - start_year > self.MAX_TERM:
            raise ValueError(f"Term cannot exceed {self.MAX_TERM} years")
        if price_of_bond <= 0 or principal <= 0 or coupon < 0:
            raise ValueError("Price and principal must be positive; coupon cannot be negative")
        self.p_bond = price_of_bond
        self.coup = coupon
        self.princ = principal
        self.years_list = list(range(1, end_year - start_year + 1))
        # filled in by Yield(), used by the chart
        self.bar_y = []
        self.reinvested_y = []
        self.scatter_y = []

    def present_value(self, rate: float) -> float:
        """Value today of all coupons and the principal, with rate as a decimal."""
        coupons = sum(self.coup * (1 + rate) ** -t for t in self.years_list)
        return coupons + self.princ * (1 + rate) ** -len(self.years_list)

    def Yield(self) -> float:
        """Yield to maturity in percent, assuming annual coupons."""
        lower, upper = -0.99, 1.0
        if self.present_value(lower) < self.p_bond:
            raise ValueError("Yield is below -99%: check your inputs")
        # raise the upper bound until it is above the answer
        while self.present_value(upper) > self.p_bond:
            upper *= 2

        # binary search: present value falls as the rate rises
        for _ in range(200):
            rate = (lower + upper) / 2
            if self.present_value(rate) > self.p_bond:
                lower = rate
            else:
                upper = rate
            if upper - lower < 1e-10:
                break

        rate = (lower + upper) / 2
        self._build_chart_data(rate)
        return rate * 100

    def _build_chart_data(self, rate: float) -> None:
        n = len(self.years_list)
        # price paid, coupons in years 1 to n-1, then principal at maturity
        self.bar_y = [-self.p_bond] + [self.coup] * (n - 1) + [self.princ]
        # every coupon, including the final one, grown to maturity
        self.reinvested_y = [self.coup * (1 + rate) ** (n - t) for t in self.years_list]
        # the same purchase price left in the bank: price * (1 + r) ** t
        self.scatter_y = [self.p_bond * (1 + rate) ** t for t in [0] + self.years_list]

