"""
안전성 엔진 (Safety Engine)
- ADI(일일섭취허용량) 기반 하드캡 계산
- 혈당지수(GI) 필터링
- 위장 민감도 기반 필터링
"""

from typing import List, Dict, Any, Tuple


class SafetyEngine:
    """대체당의 안전성을 평가하고 필터링하는 엔진"""
    
    # 안전성 기준 상수
    GI_SAFE_THRESHOLD = 55  # GI < 55를 안전 범위로 설정
    STOMACH_SENSITIVITY_HIGH_THRESHOLD = 4  # 민감도 4~5는 높음
    SIDE_EFFECT_RISK_HIGH = 3  # 위험도 3 이상은 높음
    
    def __init__(self):
        """안전성 엔진 초기화"""
        pass
    
    # ============= ADI 계산 로직 =============
    def calculate_adi_hard_cap(self, weight: float, adi_limit: float) -> float:
        """
        체중과 ADI(일일섭취허용량)로부터 최대 안전 섭취량 계산
        
        Args:
            weight: 사용자 체중 (kg)
            adi_limit: 대체당의 ADI 기준 (mg/kg/day)
        
        Returns:
            최대 안전 섭취량 (mg/day)
        """
        return weight * adi_limit
    
    
    def calculate_remaining_adi_capacity(
        self, 
        weight: float, 
        adi_limit: float, 
        already_consumed: float = 0.0
    ) -> float:
        """
        남은 ADI 용량 계산 (이미 섭취한 양 고려)
        
        Args:
            weight: 사용자 체중 (kg)
            adi_limit: 대체당의 ADI 기준 (mg/kg/day)
            already_consumed: 이미 섭취한 양 (mg/day)
        
        Returns:
            남은 안전 섭취량 (mg/day)
        """
        max_adi = self.calculate_adi_hard_cap(weight, adi_limit)
        remaining = max_adi - already_consumed
        return max(0, remaining)  # 음수가 되지 않도록 처리
    
    
    def get_adi_safety_score(self, usage_ratio: float) -> float:
        """
        ADI 사용 비율에 따른 안전성 점수 (0~100)
        사용 비율이 낮을수록 높은 점수
        
        Args:
            usage_ratio: ADI 사용 비율 (0~1 범위)
        
        Returns:
            안전성 점수 (0~100)
        """
        if usage_ratio < 0:
            usage_ratio = 0
        elif usage_ratio > 1:
            usage_ratio = 1
        
        # 선형 점수: 0% 사용 시 100점, 100% 사용 시 0점
        return (1 - usage_ratio) * 100
    
    
    # ============= GI 필터링 로직 =============
    def is_gi_safe(self, gi_index: float) -> bool:
        """
        혈당지수가 안전 범위 내인지 확인
        
        Args:
            gi_index: 혈당지수 (0~100)
        
        Returns:
            안전 여부 (True: 안전, False: 위험)
        """
        return gi_index < self.GI_SAFE_THRESHOLD
    
    
    def categorize_gi(self, gi_index: float) -> str:
        """
        GI 지수를 카테고리로 분류
        
        Args:
            gi_index: 혈당지수
        
        Returns:
            카테고리 문자열 ('Low', 'Medium', 'High')
        """
        if gi_index < 55:
            return "Low"
        elif gi_index < 70:
            return "Medium"
        else:
            return "High"
    
    
    # ============= 위장 민감도 필터링 로직 =============
    def is_stomach_safe(
        self, 
        user_stomach_sensitivity: int, 
        sweetener_side_effect_risk: int
    ) -> bool:
        """
        사용자의 위장 민감도와 대체당의 부작용 위험도를 비교
        
        Args:
            user_stomach_sensitivity: 사용자 위장 민감도 (1~5)
            sweetener_side_effect_risk: 대체당 부작용 위험도 (1~5)
        
        Returns:
            안전 여부 (True: 안전, False: 위험)
        """
        # 사용자의 민감도가 높을수록, 대체당의 위험도는 낮아야 함
        # 예: 민감도 5인 사용자는 위험도 2 이하만 사용 가능
        max_allowable_risk = 6 - user_stomach_sensitivity
        return sweetener_side_effect_risk <= max_allowable_risk
    
    
    def get_stomach_compatibility_score(
        self,
        user_stomach_sensitivity: int,
        sweetener_side_effect_risk: int
    ) -> float:
        """
        위장 민감도 기반 호환성 점수 (0~100)
        
        Args:
            user_stomach_sensitivity: 사용자 위장 민감도 (1~5)
            sweetener_side_effect_risk: 대체당 부작용 위험도 (1~5)
        
        Returns:
            호환성 점수 (0~100)
        """
        if not self.is_stomach_safe(user_stomach_sensitivity, sweetener_side_effect_risk):
            return 0  # 안전하지 않으면 0점
        
        # 안전하면, 위험도가 낮을수록 높은 점수
        risk_gap = sweetener_side_effect_risk - (6 - user_stomach_sensitivity)
        max_score = 100
        
        # 안전한 범위 내에서도 위험도가 낮을수록 더 높은 점수
        score = max_score * (1 - (sweetener_side_effect_risk / 5))
        return max(0, min(100, score))
    
    
    # ============= 통합 안전성 평가 =============
    def evaluate_sweetener_safety(
        self,
        sweetener: Dict[str, Any],
        user_weight: float,
        user_stomach_sensitivity: int,
        already_consumed: float = 0.0
    ) -> Tuple[bool, Dict[str, Any]]:
        """
        대체당의 종합 안전성을 평가
        
        Args:
            sweetener: 대체당 정보 딕셔너리
            user_weight: 사용자 체중 (kg)
            user_stomach_sensitivity: 사용자 위장 민감도 (1~5)
            already_consumed: 이미 섭취한 양 (mg)
        
        Returns:
            (안전 여부, 상세 평가 결과 딕셔너리)
        """
        result = {
            "sweetener_name": sweetener.get("name", "Unknown"),
            "is_safe": True,
            "safety_reasons": [],
            "warnings": [],
            "scores": {}
        }
        
        # 1. GI 필터 확인
        gi_index = sweetener.get("gi_index", 100)
        gi_safe = self.is_gi_safe(gi_index)
        result["scores"]["gi_safety"] = (0 if not gi_safe else 100)
        
        if not gi_safe:
            result["is_safe"] = False
            result["warnings"].append(
                f"높은 혈당지수({gi_index}). 낮은 GI 대체당을 권장합니다."
            )
        else:
            result["safety_reasons"].append(
                f"혈당지수({gi_index}) - 안전 범위 내"
            )
        
        # 2. ADI 하드캡 확인
        adi_limit = sweetener.get("adi_limit", 0)
        adi_hard_cap = self.calculate_adi_hard_cap(user_weight, adi_limit)
        remaining_capacity = self.calculate_remaining_adi_capacity(
            user_weight, adi_limit, already_consumed
        )
        usage_ratio = already_consumed / adi_hard_cap if adi_hard_cap > 0 else 0
        adi_safety_score = self.get_adi_safety_score(usage_ratio)
        
        result["scores"]["adi_safety"] = adi_safety_score
        result["adi_info"] = {
            "hard_cap_mg": adi_hard_cap,
            "remaining_capacity_mg": remaining_capacity,
            "usage_ratio": min(1.0, usage_ratio),
            "usage_percentage": min(100, usage_ratio * 100)
        }
        
        if already_consumed > adi_hard_cap:
            result["is_safe"] = False
            result["warnings"].append(
                f"ADI 초과: {already_consumed:.1f}mg / {adi_hard_cap:.1f}mg"
            )
        else:
            result["safety_reasons"].append(
                f"ADI 안전 범위 내 (사용률: {usage_ratio*100:.1f}%)"
            )
        
        # 3. 위장 민감도 필터 확인
        side_effect_risk = sweetener.get("side_effect_risk", 3)
        stomach_safe = self.is_stomach_safe(user_stomach_sensitivity, side_effect_risk)
        stomach_score = self.get_stomach_compatibility_score(
            user_stomach_sensitivity, side_effect_risk
        )
        
        result["scores"]["stomach_compatibility"] = stomach_score
        result["stomach_info"] = {
            "user_sensitivity": user_stomach_sensitivity,
            "sweetener_risk": side_effect_risk,
            "is_compatible": stomach_safe
        }
        
        if not stomach_safe:
            result["is_safe"] = False
            result["warnings"].append(
                f"위장 민감도(민감도 {user_stomach_sensitivity})에 맞지 않음"
            )
        else:
            result["safety_reasons"].append(
                f"위장 민감도 호환 가능"
            )
        
        # 4. 종합 안전성 점수
        scores = list(result["scores"].values())
        if scores:
            result["overall_safety_score"] = sum(scores) / len(scores)
        else:
            result["overall_safety_score"] = 0
        
        return result["is_safe"], result
    
    
    def filter_safe_sweeteners(
        self,
        sweeteners: List[Dict[str, Any]],
        user_weight: float,
        user_stomach_sensitivity: int,
        already_consumed_dict: Dict[int, float] = None
    ) -> List[Dict[str, Any]]:
        """
        대체당 리스트를 안전성 기준으로 필터링
        
        Args:
            sweeteners: 대체당 정보 리스트
            user_weight: 사용자 체중 (kg)
            user_stomach_sensitivity: 사용자 위장 민감도
            already_consumed_dict: 각 대체당별 이미 섭취한 양 {sweetener_id: mg}
        
        Returns:
            필터링된 안전한 대체당 리스트
        """
        if already_consumed_dict is None:
            already_consumed_dict = {}
        
        safe_sweeteners = []
        
        for sweetener in sweeteners:
            sweetener_id = sweetener.get("id")
            already_consumed = already_consumed_dict.get(sweetener_id, 0.0)
            
            is_safe, _ = self.evaluate_sweetener_safety(
                sweetener,
                user_weight,
                user_stomach_sensitivity,
                already_consumed
            )
            
            if is_safe:
                safe_sweeteners.append(sweetener)
        
        return safe_sweeteners
