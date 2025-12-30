"""
Fuzzy Logic System for Game Performance Rating
"""

class FuzzyLogicRater:
    """Fuzzy logic system to rate game performance"""
    
    def __init__(self):
        pass
    
    def triangular_membership(self, x, a, b, c):
        """Triangular membership function"""
        if x <= a or x >= c:
            return 0.0
        elif a < x <= b:
            return (x - a) / (b - a)
        else:  # b < x < c
            return (c - x) / (c - b)
    
    def trapezoidal_membership(self, x, a, b, c, d):
        """Trapezoidal membership function"""
        if x <= a or x >= d:
            return 0.0
        elif a < x <= b:
            return (x - a) / (b - a)
        elif b < x <= c:
            return 1.0
        else:  # c < x < d
            return (d - x) / (d - a)
    
    def fuzzify_efficiency(self, efficiency):
        """Fuzzify path efficiency (0-100)"""
        low = self.trapezoidal_membership(efficiency, 0, 0, 30, 50)
        medium = self.triangular_membership(efficiency, 30, 50, 70)
        high = self.trapezoidal_membership(efficiency, 60, 70, 100, 100)
        return {'low': low, 'medium': medium, 'high': high}
    
    def fuzzify_defense(self, defense):
        """Fuzzify defense score (0-100)"""
        poor = self.trapezoidal_membership(defense, 0, 0, 20, 40)
        fair = self.triangular_membership(defense, 30, 50, 70)
        good = self.trapezoidal_membership(defense, 60, 80, 100, 100)
        return {'poor': poor, 'fair': fair, 'good': good}
    
    def fuzzify_survival(self, survival):
        """Fuzzify survival/health score (0-100)"""
        critical = self.trapezoidal_membership(survival, 0, 0, 15, 30)
        moderate = self.triangular_membership(survival, 20, 40, 60)
        excellent = self.trapezoidal_membership(survival, 50, 70, 100, 100)
        return {'critical': critical, 'moderate': moderate, 'excellent': excellent}
    
    def apply_fuzzy_rules(self, eff_fuzzy, def_fuzzy, surv_fuzzy):
        """Apply fuzzy rules to determine game rating"""
        legendary = 0.0
        normal = 0.0
        one_sided = 0.0
        
        # LEGENDARY RULES
        legendary = max(legendary, min(eff_fuzzy['high'], def_fuzzy['good'], surv_fuzzy['excellent']))
        legendary = max(legendary, min(eff_fuzzy['high'], def_fuzzy['good'], surv_fuzzy['moderate']) * 0.8)
        legendary = max(legendary, min(eff_fuzzy['high'], def_fuzzy['fair'], surv_fuzzy['excellent']) * 0.7)
        
        # ONE-SIDED RULES
        one_sided = max(one_sided, surv_fuzzy['critical'])
        one_sided = max(one_sided, min(eff_fuzzy['low'], surv_fuzzy['moderate']))
        one_sided = max(one_sided, min(eff_fuzzy['low'], def_fuzzy['poor']))
        one_sided = max(one_sided, min(def_fuzzy['poor'], surv_fuzzy['critical']))
        
        # NORMAL RULES
        normal = max(normal, min(eff_fuzzy['medium'], def_fuzzy['fair']))
        normal = max(normal, min(eff_fuzzy['medium'], surv_fuzzy['moderate']))
        normal = max(normal, min(eff_fuzzy['high'], surv_fuzzy['moderate'], def_fuzzy['fair']))
        normal = max(normal, min(eff_fuzzy['low'], surv_fuzzy['excellent']))
        
        return {'legendary': legendary, 'normal': normal, 'one_sided': one_sided}
    
    def defuzzify(self, fuzzy_output):
        """Convert fuzzy output to crisp rating"""
        max_membership = max(fuzzy_output.values())
        
        if max_membership < 0.3:
            return "NORMAL", max_membership
        
        for category, value in fuzzy_output.items():
            if value == max_membership:
                return category.upper(), value
        
        return "NORMAL", max_membership
    
    def rate_performance(self, cells_traversed, optimal_path_length, blocks_received, final_health, reached_goal):
        """Main method to rate a player's performance"""
        if cells_traversed > 0 and optimal_path_length > 0:
            efficiency = min(100, (optimal_path_length / cells_traversed) * 100)
        else:
            efficiency = 0
        
        max_blocks = 15
        defense = max(0, ((max_blocks - blocks_received) / max_blocks) * 100)
        survival = final_health
        
        if not reached_goal:
            efficiency *= 0.3
            survival *= 0.5
        
        eff_fuzzy = self.fuzzify_efficiency(efficiency)
        def_fuzzy = self.fuzzify_defense(defense)
        surv_fuzzy = self.fuzzify_survival(survival)
        
        fuzzy_output = self.apply_fuzzy_rules(eff_fuzzy, def_fuzzy, surv_fuzzy)
        rating, confidence = self.defuzzify(fuzzy_output)
        
        return {
            'rating': rating,
            'confidence': confidence,
            'efficiency': efficiency,
            'defense': defense,
            'survival': survival,
            'fuzzy_output': fuzzy_output
        }