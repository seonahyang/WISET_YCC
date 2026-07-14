from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv
from supabase import create_client, Client
from uuid import UUID

from schemas import (
    UserProfileCreate, UserProfileResponse,
    SweetenerRuleCreate, SweetenerRuleResponse,
    SensoryMockCreate, SensoryMockResponse,
    RecommendationRequest, RecommendationResponse, RecipeRecommendation,
    HealthCheckResponse
)
from queries import (
    create_user_profile, get_user_profile, update_user_profile, delete_user_profile,
    create_sweetener_rule, get_all_sweeteners, get_sweetener_by_id, get_sweetener_by_name,
    create_sensory_data, get_all_sensory_data, get_sensory_data_by_id,
    get_safe_sweeteners
)
from safety_engine import SafetyEngine
from recommendation_engine import RecommendationEngine


# ============= 환경 설정 =============
load_dotenv()

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")

if not url or not key:
    raise ValueError("SUPABASE_URL 또는 SUPABASE_KEY가 설정되지 않았습니다. .env 파일을 확인하세요.")

supabase: Client = create_client(url, key)

# 엔진 초기화
safety_engine = SafetyEngine()
recommendation_engine = RecommendationEngine()


# ============= 애플리케이션 생성 =============
@asynccontextmanager
async def lifespan(app: FastAPI):
    """애플리케이션 시작 및 종료 처리"""
    print(" AI 저당 음료 듀얼 엔진 API 서버 시작됨")
    print(f"   Supabase URL: {url}")
    print("   안전성 엔진 (Safety Engine) 로드 완료")
    print("   추천 엔진 (Recommendation Engine) 로드 완료")
    yield
    print(" 서버 종료됨")


app = FastAPI(
    title="AI 기반 개인 맞춤형 저당 음료 추천 시스템",
    description="듀얼 엔진 구조: 안전성 엔진 + 추천 엔진",
    version="1.0.0",
    lifespan=lifespan
)

# CORS 설정 (프론트엔드 접근 허용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============= 헬스 체크 엔드포인트 =============
@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """서버 상태 확인 및 Supabase 연결 테스트"""
    try:
        # Supabase 연결 테스트
        test_response = supabase.table("User_Profile").select("id").limit(1).execute()
        supabase_connected = True
    except Exception as e:
        supabase_connected = False
        print(f"❌ Supabase 연결 실패: {str(e)}")
    
    return HealthCheckResponse(
        message="백엔드 서버가 정상 작동 중",
        status="success",
        supabase_connected=supabase_connected
    )


# ============= User Profile 엔드포인트 =============
@app.post("/users/create", response_model=UserProfileResponse, tags=["User Profile"])
async def create_user(user_data: UserProfileCreate):
    """새로운 사용자 프로필 생성"""
    try:
        result = await create_user_profile(supabase, user_data)
        if result:
            return result
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="사용자 프로필 생성 중 오류 발생"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get("/users/{user_id}", response_model=UserProfileResponse, tags=["User Profile"])
async def retrieve_user(user_id: UUID):
    """사용자 프로필 조회"""
    try:
        result = await get_user_profile(supabase, user_id)
        if result:
            return result
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"사용자 ID {user_id}를 찾을 수 없습니다"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.put("/users/{user_id}", response_model=UserProfileResponse, tags=["User Profile"])
async def update_user(user_id: UUID, user_data: UserProfileCreate):
    """사용자 프로필 업데이트"""
    try:
        update_data = user_data.dict()
        result = await update_user_profile(supabase, user_id, update_data)
        if result:
            return result
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"사용자 ID {user_id}를 찾을 수 없습니다"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.delete("/users/{user_id}", tags=["User Profile"])
async def remove_user(user_id: UUID):
    """사용자 프로필 삭제"""
    try:
        success = await delete_user_profile(supabase, user_id)
        if success:
            return {"message": f"사용자 {user_id} 삭제 완료", "status": "success"}
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"사용자 ID {user_id}를 찾을 수 없습니다"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# ============= Sweetener Rule 엔드포인트 =============
@app.post("/sweeteners/add", response_model=SweetenerRuleResponse, tags=["Sweeteners"])
async def add_sweetener(sweetener_data: SweetenerRuleCreate):
    """새로운 대체당 규칙 추가"""
    try:
        result = await create_sweetener_rule(supabase, sweetener_data)
        if result:
            return result
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="대체당 규칙 생성 중 오류 발생"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get("/sweeteners/all", tags=["Sweeteners"])
async def list_all_sweeteners():
    """모든 대체당 조회"""
    try:
        result = await get_all_sweeteners(supabase)
        return {"sweeteners": result, "count": len(result), "status": "success"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get("/sweeteners/{sweetener_id}", response_model=SweetenerRuleResponse, tags=["Sweeteners"])
async def get_sweetener(sweetener_id: int):
    """특정 대체당 조회 (ID로)"""
    try:
        result = await get_sweetener_by_id(supabase, sweetener_id)
        if result:
            return result
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"대체당 ID {sweetener_id}를 찾을 수 없습니다"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get("/sweeteners/name/{name}", tags=["Sweeteners"])
async def get_sweetener_by_name_endpoint(name: str):
    """특정 대체당 조회 (이름으로)"""
    try:
        result = await get_sweetener_by_name(supabase, name)
        if result:
            return result
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"대체당 '{name}'을 찾을 수 없습니다"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# ============= Sensory Data 엔드포인트 =============
@app.post("/sensory/add", response_model=SensoryMockResponse, tags=["Sensory Data"])
async def add_sensory_data(sensory_data: SensoryMockCreate):
    """새로운 관능평가 데이터 추가"""
    try:
        result = await create_sensory_data(supabase, sensory_data)
        if result:
            return result
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="관능평가 데이터 생성 중 오류 발생"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get("/sensory/all", tags=["Sensory Data"])
async def list_all_sensory_data():
    """모든 관능평가 데이터 조회"""
    try:
        result = await get_all_sensory_data(supabase)
        return {"sensory_data": result, "count": len(result), "status": "success"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get("/sensory/{sensory_id}", response_model=SensoryMockResponse, tags=["Sensory Data"])
async def get_sensory_data(sensory_id: int):
    """특정 관능평가 데이터 조회"""
    try:
        result = await get_sensory_data_by_id(supabase, sensory_id)
        if result:
            return result
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"관능평가 데이터 ID {sensory_id}를 찾을 수 없습니다"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# ============= 안전성 평가 엔드포인트 =============
@app.get("/safety/evaluate/{user_id}/{sweetener_id}", tags=["Safety Evaluation"])
async def evaluate_safety(user_id: UUID, sweetener_id: int):
    """특정 사용자-대체당 조합의 안전성 평가"""
    try:
        # 사용자 정보 조회
        user = await get_user_profile(supabase, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"사용자 ID {user_id}를 찾을 수 없습니다"
            )
        
        # 대체당 정보 조회
        sweetener = await get_sweetener_by_id(supabase, sweetener_id)
        if not sweetener:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"대체당 ID {sweetener_id}를 찾을 수 없습니다"
            )
        
        # 안전성 평가
        is_safe, safety_result = safety_engine.evaluate_sweetener_safety(
            sweetener,
            user["weight"],
            user["stomach_sensitivity"]
        )
        
        return {
            "user_id": user_id,
            "sweetener_id": sweetener_id,
            "sweetener_name": sweetener["name"],
            "is_safe": is_safe,
            "evaluation": safety_result,
            "status": "success"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get("/safety/safe-sweeteners/{user_id}", tags=["Safety Evaluation"])
async def get_safe_sweeteners_for_user(user_id: UUID):
    """사용자의 위장 민감도에 맞는 안전한 대체당 필터링"""
    try:
        # 사용자 정보 조회
        user = await get_user_profile(supabase, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"사용자 ID {user_id}를 찾을 수 없습니다"
            )
        
        # 안전한 대체당 필터링
        safe_sweeteners = await get_safe_sweeteners(
            supabase,
            user["stomach_sensitivity"]
        )
        
        return {
            "user_id": user_id,
            "stomach_sensitivity": user["stomach_sensitivity"],
            "safe_sweeteners": safe_sweeteners,
            "count": len(safe_sweeteners),
            "status": "success"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# ============= 추천 엔드포인트 (핵심) =============
@app.post("/recommend", response_model=RecommendationResponse, tags=["Recommendation"])
async def get_recommendations(request: RecommendationRequest, top_n: int = 5):
    """
    사용자에게 맞춤형 저당 음료 추천 (듀얼 엔진 통합)
    
    1. 안전성 엔진: ADI, GI, 위장 민감도 필터
    2. 추천 엔진: 관능평가 + 사용자 취향 기반 추천
    """
    try:
        # Step 1: 사용자 정보 조회
        user = await get_user_profile(supabase, request.user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"사용자 ID {request.user_id}를 찾을 수 없습니다"
            )
        
        # Step 2: 모든 대체당 및 관능평가 데이터 조회
        all_sweeteners = await get_all_sweeteners(supabase)
        sensory_data = await get_all_sensory_data(supabase)
        
        if not sensory_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="관능평가 데이터가 충분하지 않습니다"
            )
        
        # Step 3: 필터링된 대체당 선택
        if request.sweetener_ids:
            filtered_sweeteners = [
                s for s in all_sweeteners if s["id"] in request.sweetener_ids
            ]
        else:
            # 모든 안전한 대체당 사용
            filtered_sweeteners = safety_engine.filter_safe_sweeteners(
                all_sweeteners,
                user["weight"],
                user["stomach_sensitivity"]
            )
        
        if not filtered_sweeteners:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="안전한 대체당이 없습니다"
            )
        
        # Step 4: 안전성 점수 계산
        safety_scores = {}
        for sweetener in filtered_sweeteners:
            _, safety_result = safety_engine.evaluate_sweetener_safety(
                sweetener,
                user["weight"],
                user["stomach_sensitivity"]
            )
            safety_scores[sweetener["id"]] = safety_result.get("overall_safety_score", 50)
        
        # Step 5: 사용자 취향 프로필 구성
        user_preferences = {
            "pref_sweetness": user.get("pref_sweetness", 0.33),
            "pref_acidity": user.get("pref_acidity", 0.33),
            "pref_flavor": user.get("pref_flavor", 0.34),
            "target_sweet": 4,  # 기본값 (프론트에서 조정 가능)
            "target_acid": 2,
            "target_flavor": 3,
        }
        
        # Step 6: 추천 생성
        recommendations = recommendation_engine.generate_personalized_recommendations(
            sensory_data,
            user_preferences,
            safety_scores,
            top_n
        )
        
        # Step 7: 응답 포맷 변환
        recipe_recommendations = []
        for rec in recommendations:
            # 해당 레시피에 맞는 대체당 찾기
            matching_sweetener = None
            for sweetener in filtered_sweeteners:
                if sweetener["name"].lower() in rec["recipe_name"].lower():
                    matching_sweetener = sweetener
                    break
            
            sweetener_name = matching_sweetener["name"] if matching_sweetener else "Unknown"
            
            recipe_recommendations.append(RecipeRecommendation(
                recipe_name=rec["recipe_name"],
                sweetener_name=sweetener_name,
                sweetener_ratio=50.0,  # 기본값 (실제로는 배합 알고리즘에서 계산)
                adi_safety_score=rec["adi_safety_score"],
                sensory_score=rec["weighted_sensory_score"],
                final_score=rec["final_recommendation_score"],
                reasoning=rec["reasoning"]
            ))
        
        return RecommendationResponse(
            user_id=request.user_id,
            recommendations=recipe_recommendations,
            status="success"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"추천 생성 중 오류: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# ============= 테스트용 대체당 초기화 엔드포인트 =============
@app.post("/initialize/sweeteners", tags=["Admin"])
async def initialize_sweeteners():
    """데이터베이스에 기본 대체당 규칙 초기화 (테스트용)"""
    try:
        default_sweeteners = [
            {
                "name": "알룰로스",
                "adi_limit": 32,  # mg/kg/day
                "gi_index": 0,
                "sweetness_ratio": 0.7,
                "side_effect_risk": 1
            },
            {
                "name": "스테비아",
                "adi_limit": 4,
                "gi_index": 0,
                "sweetness_ratio": 0.3,
                "side_effect_risk": 1
            },
            {
                "name": "에리스리톨",
                "adi_limit": 0.9,
                "gi_index": 1,
                "sweetness_ratio": 0.6,
                "side_effect_risk": 3
            },
            {
                "name": "자일리톨",
                "adi_limit": 0.5,
                "gi_index": 8,
                "sweetness_ratio": 1.0,
                "side_effect_risk": 2
            }
        ]
        
        created_count = 0
        for sweetener_data in default_sweeteners:
            try:
                result = await create_sweetener_rule(
                    supabase,
                    SweetenerRuleCreate(**sweetener_data)
                )
                if result:
                    created_count += 1
            except:
                pass  # 이미 존재하면 스킵
        
        return {
            "message": f"대체당 {created_count}개 초기화 완료",
            "status": "success"
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# ============= 루트 엔드포인트 =============
@app.get("/", tags=["Info"])
async def root():
    """API 정보"""
    return {
        "message": "AI 기반 개인 맞춤형 저당 음료 추천 시스템 (듀얼 엔진)",
        "status": "running",
        "version": "1.0.0",
        "engines": [
            " 안전성 엔진 (Safety Engine)",
            " 추천 엔진 (Recommendation Engine)"
        ],
        "docs": "/docs",
        "redoc": "/redoc"
    }
