"""
추천 엔진 (Recommendation Engine)
- 관능평가 데이터 기반 거리 가중 예측 (Distance-Weighted Prediction)
- 사용자 취향 가중치 적용
- 종합점수 계산 및 순위 매김
"""

import math
from typing import List, Dict, Any, Tuple, Optional


class RecommendationEngine:
    """관능평가 데이터를 기반으로 개인 맞춤형 음료를 추천하는 엔진"""
    
    # 점수 가중치 기본값
    DEFAULT_PREF_SWEETNESS = 0.33
    DEFAULT_PREF_ACIDITY = 0.33
    DEFAULT_PREF_FLAVOR = 0.34
    
    def __init__(self):
        """추천 엔진 초기화"""
        pass
    
    # ============= 거리 계산 로직 =============
    def calculate_sensory_distance(
        self,
        target_sweet: float,
        target_acid: float,
        target_flavor: float,
        recipe_sweet: float,
        recipe_acid: float,
        recipe_flavor: float
    ) -> float:
        """
        다차원 공간에서 사용자의 취향과 배합 레시피 간의 유클리디안 거리 계산
        
        Args:
            target_sweet: 사용자가 원하는 단맛 점수 (1~7)
            target_acid: 사용자가 원하는 산미 점수 (1~7)
            target_flavor: 사용자가 원하는 향 점수 (1~7)
            recipe_sweet: 배합 레시피의 단맛 점수 (1~7)
            recipe_acid: 배합 레시피의 산미 점수 (1~7)
            recipe_flavor: 배합 레시피의 향 점수 (1~7)
        
        Returns:
            거리값 (작을수록 더 유사)
        """
        distance_squared = (
            (target_sweet - recipe_sweet) ** 2 +
            (target_acid - recipe_acid) ** 2 +
            (target_flavor - recipe_flavor) ** 2
        )
        return math.sqrt(distance_squared)
    
    
    def calculate_distance_weight(self, distance: float, decay_factor: float = 1.0) -> float:
        """
        거리에 기반한 가중치 계산 (거리가 가까울수록 높은 가중치)
        가우시안 커널 함수 사용: weight = exp(-distance^2 / (2 * decay_factor^2))
        
        Args:
            distance: 유클리디안 거리
            decay_factor: 감쇠 계수 (기본값 1.0, 작을수록 거리에 민감)
        
        Returns:
            가중치 (0~1 범위)
        """
        if decay_factor <= 0:
            decay_factor = 1.0
        
        weight = math.exp(-(distance ** 2) / (2 * (decay_factor ** 2)))
        return max(0, min(1, weight))
    
    
    # ============= 사용자 취향 프로필 분석 =============
    def analyze_user_preference(
        self,
        pref_sweetness: float,
        pref_acidity: float,
        pref_flavor: float
    ) -> Dict[str, Any]:
        """
        사용자의 취향 가중치를 분석하고 정규화
        
        Args:
            pref_sweetness: 단맛 가중치 (0~1)
            pref_acidity: 산미 가중치 (0~1)
            pref_flavor: 향 가중치 (0~1)
        
        Returns:
            정규화된 취향 프로필
        """
        total = pref_sweetness + pref_acidity + pref_flavor
        
        if total == 0:
            # 모든 가중치가 0이면 동일 배분
            normalized_sweetness = self.DEFAULT_PREF_SWEETNESS
            normalized_acidity = self.DEFAULT_PREF_ACIDITY
            normalized_flavor = self.DEFAULT_PREF_FLAVOR
        else:
            # 입력값으로 정규화
            normalized_sweetness = pref_sweetness / total
            normalized_acidity = pref_acidity / total
            normalized_flavor = pref_flavor / total
        
        return {
            "sweetness_weight": normalized_sweetness,
            "acidity_weight": normalized_acidity,
            "flavor_weight": normalized_flavor,
            "primary_preference": max(
                ("sweetness", normalized_sweetness),
                ("acidity", normalized_acidity),
                ("flavor", normalized_flavor),
                key=lambda x: x[1]
            )[0]
        }
    
    
    # ============= 종합점수 계산 =============
    def calculate_weighted_score(
        self,
        sweet_score: float,
        acid_score: float,
        flavor_score: float,
        pref_sweetness: float,
        pref_acidity: float,
        pref_flavor: float
    ) -> float:
        """
        사용자의 취향 가중치를 적용한 종합점수 계산 (0~10 범위)
        
        Args:
            sweet_score: 단맛 점수 (1~7)
            acid_score: 산미 점수 (1~7)
            flavor_score: 향 점수 (1~7)
            pref_sweetness: 단맛 선호도 (0~1)
            pref_acidity: 산미 선호도 (0~1)
            pref_flavor: 향 선호도 (0~1)
        
        Returns:
            가중 종합점수 (0~10)
        """
        # 7점 척도를 10점 척도로 변환
        sweet_score_10 = (sweet_score / 7.0) * 10
        acid_score_10 = (acid_score / 7.0) * 10
        flavor_score_10 = (flavor_score / 7.0) * 10
        
        # 정규화된 가중치
        total_weight = pref_sweetness + pref_acidity + pref_flavor
        if total_weight == 0:
            return 0
        
        normalized_sweetness = pref_sweetness / total_weight
        normalized_acidity = pref_acidity / total_weight
        normalized_flavor = pref_flavor / total_weight
        
        # 가중 평균
        weighted_score = (
            sweet_score_10 * normalized_sweetness +
            acid_score_10 * normalized_acidity +
            flavor_score_10 * normalized_flavor
        )
        
        return max(0, min(10, weighted_score))
    
    
    def calculate_base_total_score_adjustment(
        self,
        calculated_weighted_score: float,
        base_total_score: float
    ) -> float:
        """
        관능평가 기본 종합점수(base_total_score)와 
        계산된 가중 점수를 결합하여 최종 평가 점수 도출
        
        Args:
            calculated_weighted_score: 사용자 취향 기반 가중점수 (0~10)
            base_total_score: 관능평가 기본 종합점수 (0~10)
        
        Returns:
            조정된 최종 점수 (0~10)
        """
        # 60% 가중점수 + 40% 기본점수 결합
        final_score = (calculated_weighted_score * 0.6) + (base_total_score * 0.4)
        return max(0, min(10, final_score))
    
    
    # ============= 추천 점수 계산 =============
    def calculate_final_recommendation_score(
        self,
        adi_safety_score: float,
        sensory_score: float,
        safety_weight: float = 0.4,
        sensory_weight: float = 0.6
    ) -> float:
        """
        안전성 점수와 관능 점수를 결합하여 최종 추천 점수 계산
        
        Args:
            adi_safety_score: ADI 안전성 점수 (0~100)
            sensory_score: 관능평가 점수 (0~10, 100점 만점으로 변환됨)
            safety_weight: 안전성 가중치 (기본 0.4)
            sensory_weight: 관능 가중치 (기본 0.6)
        
        Returns:
            최종 추천 점수 (0~100)
        """
        # 감각점수를 100점 만점으로 정규화
        sensory_score_100 = sensory_score * 10
        
        # 가중 결합
        final_score = (
            adi_safety_score * safety_weight +
            sensory_score_100 * sensory_weight
        )
        
        return max(0, min(100, final_score))
    
    
    # ============= 개인 맞춤 추천 =============
    def generate_personalized_recommendations(
        self,
        sensory_data: List[Dict[str, Any]],
        user_preferences: Dict[str, float],
        safety_scores: Dict[int, float],
        top_n: int = 5
    ) -> List[Dict[str, Any]]:
        """
        관능평가 데이터와 사용자 취향을 기반으로 상위 N개 추천 생성
        
        Args:
            sensory_data: 관능평가 데이터 리스트
            user_preferences: 사용자 취향 {
                'pref_sweetness': float,
                'pref_acidity': float,
                'pref_flavor': float,
                'target_sweet': float,
                'target_acid': float,
                'target_flavor': float
            }
            safety_scores: 대체당별 안전성 점수 {sweetener_id: score}
            top_n: 반환할 상위 추천 개수
        
        Returns:
            추천 레시피 리스트 (점수순 정렬)
        """
        recommendations = []
        
        target_sweet = user_preferences.get("target_sweet", 4)
        target_acid = user_preferences.get("target_acid", 2)
        target_flavor = user_preferences.get("target_flavor", 3)
        
        for recipe in sensory_data:
            recipe_id = recipe.get("id")
            recipe_name = recipe.get("recipe_name", "Unknown")
            sweet_score = recipe.get("sweet_score", 4)
            acid_score = recipe.get("acid_score", 2)
            flavor_score = recipe.get("flavor_score", 3)
            base_total_score = recipe.get("base_total_score", 5)
            
            # 1. 거리 계산
            distance = self.calculate_sensory_distance(
                target_sweet, target_acid, target_flavor,
                sweet_score, acid_score, flavor_score
            )
            
            # 2. 거리 기반 가중치
            distance_weight = self.calculate_distance_weight(distance, decay_factor=1.5)
            
            # 3. 취향 가중 점수
            weighted_score = self.calculate_weighted_score(
                sweet_score, acid_score, flavor_score,
                user_preferences.get("pref_sweetness", 0.33),
                user_preferences.get("pref_acidity", 0.33),
                user_preferences.get("pref_flavor", 0.34)
            )
            
            # 4. 기본 종합점수 반영
            final_sensory_score = self.calculate_base_total_score_adjustment(
                weighted_score, base_total_score
            )
            
            # 5. 안전성 점수 (대체당이 없는 경우 기본값)
            adi_safety_score = safety_scores.get(recipe_id, 80)
            
            # 6. 최종 추천 점수
            final_score = self.calculate_final_recommendation_score(
                adi_safety_score, final_sensory_score
            )
            
            recommendations.append({
                "recipe_id": recipe_id,
                "recipe_name": recipe_name,
                "sensory_distance": round(distance, 2),
                "distance_weight": round(distance_weight, 3),
                "weighted_sensory_score": round(final_sensory_score, 2),
                "adi_safety_score": round(adi_safety_score, 2),
                "final_recommendation_score": round(final_score, 2),
                "reasoning": self._generate_recommendation_reasoning(
                    distance, distance_weight, final_sensory_score
                )
            })
        
        # 최종 점수 기준으로 내림차순 정렬
        recommendations.sort(
            key=lambda x: x["final_recommendation_score"],
            reverse=True
        )
        
        return recommendations[:top_n]
    
    
    def _generate_recommendation_reasoning(
        self,
        distance: float,
        distance_weight: float,
        sensory_score: float
    ) -> str:
        """
        추천 이유 자동 생성
        
        Args:
            distance: 거리값
            distance_weight: 거리 기반 가중치
            sensory_score: 감각 점수
        
        Returns:
            추천 이유 텍스트
        """
        reasons = []
        
        if distance < 1.0:
            reasons.append("사용자의 취향과 매우 유사한 프로필")
        elif distance < 2.0:
            reasons.append("사용자의 취향과 유사한 특성")
        else:
            reasons.append("사용자의 기본 선호도를 고려")
        
        if distance_weight > 0.8:
            reasons.append("높은 호환성")
        elif distance_weight > 0.5:
            reasons.append("중간 수준의 호환성")
        
        if sensory_score >= 8:
            reasons.append("우수한 관능평가 점수")
        elif sensory_score >= 6:
            reasons.append("양호한 관능평가 점수")
        
        return " | ".join(reasons)
    
    
    # ============= 대체당별 추천 =============
    def rank_sweeteners_by_compatibility(
        self,
        user_preferences: Dict[str, float],
        sensory_data: List[Dict[str, Any]],
        sweetener_info: Dict[int, Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        각 대체당의 특성에 맞는 추천 배합을 순위로 제시
        
        Args:
            user_preferences: 사용자 취향 정보
            sensory_data: 관능평가 데이터
            sweetener_info: 대체당 정보 {sweetener_id: {...}}
        
        Returns:
            대체당별 최고 호환 레시피 리스트
        """
        sweetener_rankings = []
        
        for sweetener_id, sweetener in sweetener_info.items():
            # 해당 대체당이 포함된 레시피 찾기 (단순화: recipe_name에 sweetener_name이 포함된 경우)
            matching_recipes = [
                recipe for recipe in sensory_data
                if sweetener.get("name", "").lower() in recipe.get("recipe_name", "").lower()
            ]
            
            if matching_recipes:
                # 가장 호환성 높은 레시피
                best_recipe = matching_recipes[0]
                
                weighted_score = self.calculate_weighted_score(
                    best_recipe.get("sweet_score", 4),
                    best_recipe.get("acid_score", 2),
                    best_recipe.get("flavor_score", 3),
                    user_preferences.get("pref_sweetness", 0.33),
                    user_preferences.get("pref_acidity", 0.33),
                    user_preferences.get("pref_flavor", 0.34)
                )
                
                sweetener_rankings.append({
                    "sweetener_id": sweetener_id,
                    "sweetener_name": sweetener.get("name"),
                    "best_recipe_name": best_recipe.get("recipe_name"),
                    "compatibility_score": round(weighted_score, 2),
                    "adi_limit": sweetener.get("adi_limit"),
                    "gi_index": sweetener.get("gi_index")
                })
        
        # 호환성 점수 기준으로 정렬
        sweetener_rankings.sort(
            key=lambda x: x["compatibility_score"],
            reverse=True
        )
        
        return sweetener_rankings
