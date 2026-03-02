from pydantic import BaseModel
from typing import Optional, List

class MortgageDocument(BaseModel):
    borrower_name: Optional[str]
    borrower_ssn: Optional[str]
    borrower_income: Optional[float]

    co_borrower_name: Optional[str]
    co_borrower_income: Optional[float]

    property_address: Optional[str]
    property_value: Optional[float]

    loan_amount: Optional[float]
    interest_rate: Optional[float]
    loan_type: Optional[str]  # FHA, VA, Conventional

    validation_errors: List[str] = []
    is_valid: bool = False
