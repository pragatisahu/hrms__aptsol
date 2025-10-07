from num2words import num2words
from datetime import date

class PayslipGenerator:
    def __init__(self, employee, basic, hra, allowances, pf, tds, month=None):
        self.employee = employee
        self.basic = basic
        self.hra = hra
        self.allowances = allowances
        self.pf = pf
        self.tds = tds
        self.month = month or date.today()
        self.period_start = date(self.month.year, self.month.month, 1)
        self.period_end = date(self.month.year, self.month.month, 28)  # simplified

    @property
    def earnings(self):
        return [
            {'name': 'Basic', 'amount': self.basic},
            {'name': 'HRA', 'amount': self.hra},
            {'name': 'Allowances', 'amount': self.allowances},
        ]

    @property
    def total_earnings(self):
        return self.basic + self.hra + self.allowances

    @property
    def deductions(self):
        return [
            {'name': 'PF', 'amount': self.pf},
            {'name': 'TDS', 'amount': self.tds},
        ]

    @property
    def total_deductions(self):
        return self.pf + self.tds

    @property
    def net_pay(self):
        return self.total_earnings - self.total_deductions

    @property
    def net_pay_words(self):
        return num2words(self.net_pay, to='currency', lang='en')
