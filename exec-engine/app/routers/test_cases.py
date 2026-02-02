from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models.api_mgmt import TestCase
from ..schemas.api_mgmt import TestCaseCreate, TestCaseUpdate, TestCaseResponse, TestCaseListResponse, ResponseModel

router = APIRouter(prefix="/test-cases", tags=["Test Cases"])

@router.post("", response_model=TestCaseResponse)
def create_test_case(test_case: TestCaseCreate, db: Session = Depends(get_db)):
    db_test_case = TestCase(
        interface_id=test_case.interface_id,
        name=test_case.name,
        case_type=test_case.case_type,
        query_params=test_case.query_params,
        header_params=test_case.header_params,
        body_definition=test_case.body_definition,
        assertions=test_case.assertions,
        post_operations=test_case.post_operations
    )
    db.add(db_test_case)
    db.commit()
    db.refresh(db_test_case)
    return TestCaseResponse(data=db_test_case)

@router.get("", response_model=TestCaseListResponse)
def list_test_cases(interface_id: int = None, db: Session = Depends(get_db)):
    query = db.query(TestCase)
    if interface_id:
        query = query.filter(TestCase.interface_id == interface_id)
    return TestCaseListResponse(data=query.all())

@router.get("/{case_id}", response_model=TestCaseResponse)
def get_test_case(case_id: int, db: Session = Depends(get_db)):
    test_case = db.query(TestCase).filter(TestCase.id == case_id).first()
    if not test_case:
        raise HTTPException(status_code=404, detail="Test case not found")
    return TestCaseResponse(data=test_case)

@router.patch("/{case_id}", response_model=TestCaseResponse)
def update_test_case(case_id: int, test_case: TestCaseUpdate, db: Session = Depends(get_db)):
    db_test_case = db.query(TestCase).filter(TestCase.id == case_id).first()
    if not db_test_case:
        raise HTTPException(status_code=404, detail="Test case not found")
    
    update_data = test_case.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_test_case, key, value)
        
    db.commit()
    db.refresh(db_test_case)
    return TestCaseResponse(data=db_test_case)

@router.delete("/{case_id}", response_model=ResponseModel)
def delete_test_case(case_id: int, db: Session = Depends(get_db)):
    db_test_case = db.query(TestCase).filter(TestCase.id == case_id).first()
    if not db_test_case:
        raise HTTPException(status_code=404, detail="Test case not found")
    
    db.delete(db_test_case)
    db.commit()
    return ResponseModel(msg="Test case deleted")
