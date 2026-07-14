from supabase import Client
from uuid import UUID
from typing import Optional, List, Dict, Any
from schemas import UserProfileCreate, SweetenerRuleCreate, SensoryMockCreate


# ============= User_Profile CRUD =============
async def create_user_profile(supabase: Client, user_data: UserProfileCreate) -> Dict[str, Any]:
    """새 사용자 프로필 생성"""
    try:
        response = supabase.table("User_Profile").insert({
            "weight": user_data.weight,
            "stomach_sensitivity": user_data.stomach_sensitivity,
            "pref_sweetness": user_data.pref_sweetness,
            "pref_acidity": user_data.pref_acidity,
            "pref_flavor": user_data.pref_flavor,
        }).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        raise Exception(f"사용자 프로필 생성 실패: {str(e)}")


async def get_user_profile(supabase: Client, user_id: UUID) -> Optional[Dict[str, Any]]:
    """사용자 프로필 조회"""
    try:
        response = supabase.table("User_Profile").select("*").eq("id", str(user_id)).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        raise Exception(f"사용자 프로필 조회 실패: {str(e)}")


async def update_user_profile(supabase: Client, user_id: UUID, user_data: Dict[str, Any]) -> Dict[str, Any]:
    """사용자 프로필 업데이트"""
    try:
        response = supabase.table("User_Profile").update(user_data).eq("id", str(user_id)).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        raise Exception(f"사용자 프로필 업데이트 실패: {str(e)}")


async def delete_user_profile(supabase: Client, user_id: UUID) -> bool:
    """사용자 프로필 삭제"""
    try:
        supabase.table("User_Profile").delete().eq("id", str(user_id)).execute()
        return True
    except Exception as e:
        raise Exception(f"사용자 프로필 삭제 실패: {str(e)}")


# ============= Sweetener_Rule CRUD =============
async def create_sweetener_rule(supabase: Client, sweetener_data: SweetenerRuleCreate) -> Dict[str, Any]:
    """새 대체당 규칙 생성"""
    try:
        data = {
            "name": sweetener_data.name,
            "adi_limit": sweetener_data.adi_limit,
            "gi_index": sweetener_data.gi_index,
            "sweetness_ratio": sweetener_data.sweetness_ratio,
        }
        if sweetener_data.side_effect_risk is not None:
            data["side_effect_risk"] = sweetener_data.side_effect_risk
        
        response = supabase.table("Sweetener_Rule").insert(data).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        raise Exception(f"대체당 규칙 생성 실패: {str(e)}")


async def get_all_sweeteners(supabase: Client) -> List[Dict[str, Any]]:
    """모든 대체당 조회"""
    try:
        response = supabase.table("Sweetener_Rule").select("*").execute()
        return response.data if response.data else []
    except Exception as e:
        raise Exception(f"대체당 조회 실패: {str(e)}")


async def get_sweetener_by_id(supabase: Client, sweetener_id: int) -> Optional[Dict[str, Any]]:
    """특정 대체당 조회"""
    try:
        response = supabase.table("Sweetener_Rule").select("*").eq("id", sweetener_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        raise Exception(f"대체당 조회 실패: {str(e)}")


async def get_sweetener_by_name(supabase: Client, name: str) -> Optional[Dict[str, Any]]:
    """이름으로 대체당 조회"""
    try:
        response = supabase.table("Sweetener_Rule").select("*").eq("name", name).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        raise Exception(f"대체당 조회 실패: {str(e)}")


async def update_sweetener_rule(supabase: Client, sweetener_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
    """대체당 규칙 업데이트"""
    try:
        response = supabase.table("Sweetener_Rule").update(data).eq("id", sweetener_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        raise Exception(f"대체당 규칙 업데이트 실패: {str(e)}")


async def delete_sweetener_rule(supabase: Client, sweetener_id: int) -> bool:
    """대체당 규칙 삭제"""
    try:
        supabase.table("Sweetener_Rule").delete().eq("id", sweetener_id).execute()
        return True
    except Exception as e:
        raise Exception(f"대체당 규칙 삭제 실패: {str(e)}")


# ============= Sensory_Mock CRUD =============
async def create_sensory_data(supabase: Client, sensory_data: SensoryMockCreate) -> Dict[str, Any]:
    """새 관능평가 데이터 생성"""
    try:
        response = supabase.table("Sensory_Mock").insert({
            "recipe_name": sensory_data.recipe_name,
            "sweet_score": sensory_data.sweet_score,
            "acid_score": sensory_data.acid_score,
            "flavor_score": sensory_data.flavor_score,
            "base_total_score": sensory_data.base_total_score,
        }).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        raise Exception(f"관능평가 데이터 생성 실패: {str(e)}")


async def get_all_sensory_data(supabase: Client) -> List[Dict[str, Any]]:
    """모든 관능평가 데이터 조회"""
    try:
        response = supabase.table("Sensory_Mock").select("*").execute()
        return response.data if response.data else []
    except Exception as e:
        raise Exception(f"관능평가 데이터 조회 실패: {str(e)}")


async def get_sensory_data_by_id(supabase: Client, sensory_id: int) -> Optional[Dict[str, Any]]:
    """특정 관능평가 데이터 조회"""
    try:
        response = supabase.table("Sensory_Mock").select("*").eq("id", sensory_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        raise Exception(f"관능평가 데이터 조회 실패: {str(e)}")


async def get_sensory_data_by_name(supabase: Client, recipe_name: str) -> Optional[Dict[str, Any]]:
    """레시피명으로 관능평가 데이터 조회"""
    try:
        response = supabase.table("Sensory_Mock").select("*").eq("recipe_name", recipe_name).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        raise Exception(f"관능평가 데이터 조회 실패: {str(e)}")


async def update_sensory_data(supabase: Client, sensory_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
    """관능평가 데이터 업데이트"""
    try:
        response = supabase.table("Sensory_Mock").update(data).eq("id", sensory_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        raise Exception(f"관능평가 데이터 업데이트 실패: {str(e)}")


async def delete_sensory_data(supabase: Client, sensory_id: int) -> bool:
    """관능평가 데이터 삭제"""
    try:
        supabase.table("Sensory_Mock").delete().eq("id", sensory_id).execute()
        return True
    except Exception as e:
        raise Exception(f"관능평가 데이터 삭제 실패: {str(e)}")


# ============= 추천 관련 쿼리 =============
async def get_safe_sweeteners(supabase: Client, user_stomach_sensitivity: int) -> List[Dict[str, Any]]:
    """사용자의 위장 민감도에 맞는 안전한 대체당 필터링"""
    try:
        # GI < 55인 대체당들만 필터링
        response = supabase.table("Sweetener_Rule").select("*").lt("gi_index", 55).execute()
        sweeteners = response.data if response.data else []
        
        # 위장 민감도가 높을수록 위험도가 낮은 대체당만 반환
        if user_stomach_sensitivity >= 4:  # 민감도 높음
            sweeteners = [s for s in sweeteners if s.get("side_effect_risk", 1) <= 2]
        
        return sweeteners
    except Exception as e:
        raise Exception(f"안전한 대체당 조회 실패: {str(e)}")
