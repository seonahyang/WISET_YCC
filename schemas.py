from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


# ============= User_Profile 모델 =============
class UserProfileCreate(BaseModel):
    """사용자 프로필 생성 요청"""
    weight: float = Field(..., gt=0, description="체중 (kg)")
    stomach_sensitivity: int = Field(..., ge=1, le=5, description="위장 민감도 (1~5)")
    pref_sweetness: float = Field(..., ge=0, le=1, description="단맛 취향 가중치 (0~1)")
    pref_acidity: float = Field(..., ge=0, le=1, description="산미 취향 가중치 (0~1)")
    pref_flavor: float = Field(..., ge=0, le=1, description="향 취향 가중치 (0~1)")


class UserProfileResponse(UserProfileCreate):
    """사용자 프로필 응답"""
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# ============= Sweetener_Rule 모델 =============
class SweetenerRuleCreate(BaseModel):
    """대체당 규칙 생성 요청"""
    name: str = Field(..., description="대체당 이름")
    adi_limit: float = Field(..., gt=0, description="ADI (mg/kg)")
    gi_index: float = Field(..., ge=0, le=100, description="혈당지수 (0~100)")
    sweetness_ratio: float = Field(..., gt=0, description="설탕 대비 단맛 비율")
    side_effect_risk: Optional[int] = Field(None, ge=1, le=5, description="위장 부작용 위험도 (1~5)")


class SweetenerRuleResponse(SweetenerRuleCreate):
    """대체당 규칙 응답"""
    id: int

    class Config:
        from_attributes = True


# ============= Sensory_Mock 모델 =============
class SensoryMockCreate(BaseModel):
    """관능평가 데이터 생성 요청"""
    recipe_name: str = Field(..., description="배합명")
    sweet_score: int = Field(..., ge=1, le=7, description="단맛 점수 (1~7)")
    acid_score: int = Field(..., ge=1, le=7, description="산미 점수 (1~7)")
    flavor_score: int = Field(..., ge=1, le=7, description="향 점수 (1~7)")
    base_total_score: float = Field(..., ge=0, le=10, description="기본 종합 점수")


class SensoryMockResponse(SensoryMockCreate):
    """관능평가 데이터 응답"""
    id: int

    class Config:
        from_attributes = True


# ============= 추천 요청/응답 모델 =============
class RecommendationRequest(BaseModel):
    """음료 추천 요청"""
    user_id: UUID = Field(..., description="사용자 ID")
    sweetener_ids: Optional[list[int]] = Field(None, description="선택할 대체당 ID 리스트 (없으면 전체)")


class RecipeRecommendation(BaseModel):
    """추천 배합 레시피"""
    recipe_name: str
    sweetener_name: str
    sweetener_ratio: float = Field(..., description="총 배합량 대비 해당 대체당 비율 (%)")
    adi_safety_score: float = Field(..., ge=0, le=100, description="ADI 안전성 점수 (0~100)")
    sensory_score: float = Field(..., ge=0, le=10, description="관능평가 기반 점수 (0~10)")
    final_score: float = Field(..., ge=0, le=100, description="최종 추천 점수 (0~100)")
    reasoning: str = Field(..., description="추천 이유")


class RecommendationResponse(BaseModel):
    """음료 추천 응답"""
    user_id: UUID
    recommendations: list[RecipeRecommendation]
    status: str = "success"


# ============= 상태 체크 모델 =============
class HealthCheckResponse(BaseModel):
    """헬스 체크 응답"""
    message: str
    status: str
    supabase_connected: bool
