"""
Recommendation Engine for Productivity and Burnout Prevention.

This module generates actionable, feature-driven recommendations based on
user behavior patterns and ML predictions.

CRITICAL DESIGN DECISION: Why Pure ML Recommendations Are Dangerous

Unlike prediction (where ML excels), recommendations require interpretability
and safety that pure ML cannot guarantee:

1. **Actionability**: Users need to understand WHY they're getting a recommendation.
   ML models can learn spurious correlations. A rule-based system ensures
   recommendations are tied to observable, understandable behaviors.

2. **Safety**: We're giving health/productivity advice. Pure ML might recommend
   "work 20 hours a day" if that pattern appears in training data from high
   performers (who are actually burning out but producing). Rules ensure
   recommendations align with established health principles.

3. **Causality vs Correlation**: ML finds correlations. "Users with X pattern
   have Y outcome" doesn't mean X causes Y. Rule-based recommendations are
   grounded in domain knowledge about causality (late-night work → sleep
   disruption → burnout is causal, not just correlated).

4. **Explainability**: "The model recommends..." is not actionable. "Your
   context switch rate is 12/hour, which research shows reduces productivity
   by 40%. Try task batching." is actionable and trustworthy.

5. **Adversarial Robustness**: Pure ML recommendations can be gamed or
   produce unexpected outputs. Rule-based systems are deterministic and
   auditable.

6. **Data Quality Dependence**: ML recommendations fail catastrophically
   with distribution shift. If training data had no examples of extreme
   patterns, ML might recommend unsafe behaviors. Rules can handle edge
   cases explicitly.

7. **Ethical/Legal**: Health recommendations based on black-box ML are
   legally risky. Rule-based systems provide audit trails.

HYBRID APPROACH: We use ML predictions to identify RISK LEVELS, but
recommendations come from RULES that interpret features. This gives us:
- ML's ability to identify complex patterns (predictions)
- Rules' safety, explainability, and actionability (recommendations)
"""
from typing import List, Dict, Optional

from ml.predict import ModelPredictor
from schemas.recommendation import RecommendationPriority


class RecommendationEngine:
    """
    Rule-based recommendation engine that generates actionable advice
    based on user behavior features and ML predictions.
    
    Uses ML predictions to identify risk levels, but generates recommendations
    through interpretable, rule-based logic tied directly to features.
    """
    
    def __init__(self):
        """Initialize the recommendation engine."""
        self.predictor = ModelPredictor()
        # Try to load models (non-blocking if models don't exist yet)
        self.predictor.load_latest_burnout_model()
        self.predictor.load_latest_productivity_model()
    
    def generate_recommendations(
        self,
        features: Dict[str, Optional[float]],
        burnout_prediction: Optional[int] = None,
        burnout_confidence: Optional[float] = None
    ) -> List[Dict[str, any]]:
        """
        Generate recommendations based on features and predictions.
        
        Args:
            features: Dictionary of feature name -> value (from feature engineering)
            burnout_prediction: Optional burnout risk prediction (0 or 1)
            burnout_confidence: Optional confidence in burnout prediction
        
        Returns:
            List of recommendation dictionaries, sorted by priority
        """
        recommendations = []
        
        # If burnout prediction not provided, try to get it
        if burnout_prediction is None and self.predictor.burnout_model_data:
            burnout_prediction, burnout_confidence, _ = self.predictor.predict_burnout_risk(features)
        
        # Generate recommendations based on feature patterns
        # Each recommendation function checks a specific condition and returns
        # a recommendation if triggered
        
        # 1. Context switching recommendations
        context_switch_rec = self._check_context_switching(features)
        if context_switch_rec:
            recommendations.append(context_switch_rec)
        
        # 2. Late-night work recommendations
        late_night_rec = self._check_late_night_work(features)
        if late_night_rec:
            recommendations.append(late_night_rec)
        
        # 3. Focus duration recommendations
        focus_rec = self._check_focus_duration(features)
        if focus_rec:
            recommendations.append(focus_rec)
        
        # 4. Session fragmentation recommendations
        fragmentation_rec = self._check_fragmentation(features)
        if fragmentation_rec:
            recommendations.append(fragmentation_rec)
        
        # 5. Burnout risk recommendations (combines ML prediction with feature interpretation)
        if burnout_prediction == 1 and burnout_confidence and burnout_confidence >= 0.6:
            burnout_rec = self._check_burnout_risk(features, burnout_confidence)
            if burnout_rec:
                recommendations.append(burnout_rec)
        
        # Sort by priority (HIGH first, then MEDIUM, then LOW)
        priority_order = {
            RecommendationPriority.HIGH: 0,
            RecommendationPriority.MEDIUM: 1,
            RecommendationPriority.LOW: 2
        }
        recommendations.sort(key=lambda r: priority_order.get(r['priority'], 99))
        
        return recommendations
    
    def _check_context_switching(self, features: Dict[str, Optional[float]]) -> Optional[Dict]:
        """
        Check for high context switching patterns.
        
        TRIGGER: context_switch_rate >= 8 per hour
        WHY IT MATTERS: Research shows context switching reduces productivity
        by up to 40% due to cognitive switching costs. High rates indicate
        constant interruption or poor task prioritization.
        """
        context_switch_rate = features.get('context_switch_rate')
        
        if context_switch_rate is None:
            return None
        
        if context_switch_rate >= 10:
            return {
                'id': 'context_switch_very_high',
                'title': 'Very High Task Switching Detected',
                'priority': RecommendationPriority.HIGH,
                'trigger_condition': f'Context switch rate is {context_switch_rate:.1f} per hour (≥10/hour)',
                'explanation': (
                    f'You\'re switching tasks {context_switch_rate:.1f} times per hour. '
                    'Research shows this level of switching reduces productivity by 40-60% '
                    'due to cognitive switching costs. Your brain needs time to re-engage '
                    'with each new task, and constant switching prevents deep work.'
                ),
                'suggested_action': (
                    'Implement task batching: group similar tasks together and complete '
                    'them in dedicated time blocks. Use time-blocking to schedule 60-90 '
                    'minute focus sessions for one type of work. Turn off notifications '
                    'during these blocks. Consider using the Pomodoro technique (25-minute '
                    'focused blocks with 5-minute breaks).'
                ),
                'related_features': ['context_switch_rate']
            }
        elif context_switch_rate >= 8:
            return {
                'id': 'context_switch_high',
                'title': 'High Task Switching Detected',
                'priority': RecommendationPriority.HIGH,
                'trigger_condition': f'Context switch rate is {context_switch_rate:.1f} per hour (≥8/hour)',
                'explanation': (
                    f'You\'re switching tasks {context_switch_rate:.1f} times per hour. '
                    'This high switching rate interrupts your focus and reduces productivity. '
                    'Each switch has a cognitive cost as your brain reorients to new tasks.'
                ),
                'suggested_action': (
                    'Try task batching: group related tasks together and handle them in '
                    'dedicated time blocks. Schedule 45-60 minute focus sessions. Minimize '
                    'interruptions by silencing notifications during focused work time.'
                ),
                'related_features': ['context_switch_rate']
            }
        elif context_switch_rate >= 5:
            return {
                'id': 'context_switch_moderate',
                'title': 'Moderate Task Switching',
                'priority': RecommendationPriority.MEDIUM,
                'trigger_condition': f'Context switch rate is {context_switch_rate:.1f} per hour (5-8/hour)',
                'explanation': (
                    f'You\'re switching tasks {context_switch_rate:.1f} times per hour. '
                    'This is manageable but could be optimized. Reducing switches will '
                    'improve focus and productivity.'
                ),
                'suggested_action': (
                    'Consider batching similar tasks together. Try scheduling 30-45 minute '
                    'blocks for focused work to reduce unnecessary task switching.'
                ),
                'related_features': ['context_switch_rate']
            }
        
        return None
    
    def _check_late_night_work(self, features: Dict[str, Optional[float]]) -> Optional[Dict]:
        """
        Check for late-night work patterns.
        
        TRIGGER: late_night_work_ratio >= 0.25 (25% of work after 10 PM)
        WHY IT MATTERS: Late-night work disrupts circadian rhythms, reduces sleep
        quality, and increases burnout risk. Chronic late work correlates with
        reduced next-day performance and long-term health issues.
        """
        late_night_ratio = features.get('late_night_work_ratio')
        
        if late_night_ratio is None:
            return None
        
        if late_night_ratio >= 0.5:
            return {
                'id': 'late_night_work_very_high',
                'title': 'Excessive Late-Night Work Pattern',
                'priority': RecommendationPriority.HIGH,
                'trigger_condition': f'{late_night_ratio*100:.0f}% of work happens after 10 PM (≥50%)',
                'explanation': (
                    f'{late_night_ratio*100:.0f}% of your work occurs after 10 PM. This pattern '
                    'severely disrupts your circadian rhythm and sleep quality. Research shows '
                    'late-night work reduces REM sleep, impairs cognitive function the next day, '
                    'and significantly increases burnout risk. Your body needs consistent sleep '
                    'patterns for recovery and performance.'
                ),
                'suggested_action': (
                    'Implement a strict work cutoff time (e.g., 9 PM). Set a hard boundary: '
                    'no work after this time. If work is necessary, complete it before dinner. '
                    'Create an evening routine that signals "work is done" (e.g., close laptop, '
                    'put phone in another room). Enforce a cooldown period before bed (no screens '
                    '30-60 minutes before sleep). If deadlines require late work, treat it as an '
                    'exception, not a pattern—and compensate with earlier start times, not later end times.'
                ),
                'related_features': ['late_night_work_ratio']
            }
        elif late_night_ratio >= 0.35:
            return {
                'id': 'late_night_work_high',
                'title': 'High Late-Night Work Pattern',
                'priority': RecommendationPriority.HIGH,
                'trigger_condition': f'{late_night_ratio*100:.0f}% of work happens after 10 PM (35-50%)',
                'explanation': (
                    f'{late_night_ratio*100:.0f}% of your work occurs after 10 PM. This pattern '
                    'disrupts your sleep cycle and increases burnout risk. Your body needs consistent '
                    'sleep schedules for optimal recovery and performance.'
                ),
                'suggested_action': (
                    'Set a work cutoff time (e.g., 9 PM) and stick to it. Create evening boundaries '
                    'that separate work from rest. If work is necessary, prioritize completing it '
                    'earlier in the day. Avoid screens 30-60 minutes before bed to improve sleep quality.'
                ),
                'related_features': ['late_night_work_ratio']
            }
        elif late_night_ratio >= 0.25:
            return {
                'id': 'late_night_work_moderate',
                'title': 'Moderate Late-Night Work Pattern',
                'priority': RecommendationPriority.MEDIUM,
                'trigger_condition': f'{late_night_ratio*100:.0f}% of work happens after 10 PM (25-35%)',
                'explanation': (
                    f'{late_night_ratio*100:.0f}% of your work occurs after 10 PM. While manageable, '
                    'this pattern can impact sleep quality and work-life balance over time.'
                ),
                'suggested_action': (
                    'Consider setting a work cutoff time to improve work-life boundaries. Try to '
                    'complete high-priority work earlier in the day when possible.'
                ),
                'related_features': ['late_night_work_ratio']
            }
        
        return None
    
    def _check_focus_duration(self, features: Dict[str, Optional[float]]) -> Optional[Dict]:
        """
        Check for focus duration patterns.
        
        TRIGGER: focus_duration_avg < 15 minutes OR > 120 minutes
        WHY IT MATTERS: Very short sessions indicate fragmentation and inability
        to sustain focus (burnout risk). Very long sessions may indicate
        hyperfocus that leads to exhaustion. Optimal range is 25-90 minutes.
        """
        focus_duration = features.get('focus_duration_avg')
        
        if focus_duration is None:
            return None
        
        if focus_duration < 10:
            return {
                'id': 'focus_duration_very_short',
                'title': 'Very Short Focus Sessions',
                'priority': RecommendationPriority.HIGH,
                'trigger_condition': f'Average focus duration is {focus_duration:.1f} minutes (<10 minutes)',
                'explanation': (
                    f'Your average focus sessions last only {focus_duration:.1f} minutes. This '
                    'extreme fragmentation prevents deep work and indicates high interruption '
                    'or difficulty maintaining concentration. Research shows it takes 15-20 minutes '
                    'to reach deep focus state—your sessions are ending before you reach it.'
                ),
                'suggested_action': (
                    'Create focused work blocks: schedule 25-minute sessions (Pomodoro technique) '
                    'with strict no-interruption rules. Turn off all notifications, close unnecessary '
                    'tabs/apps, and use a "do not disturb" mode. Start with one 25-minute block per '
                    'day and gradually increase. Use a timer to track your focus time. If you find '
                    'yourself checking phone/email during these blocks, identify the source of '
                    'interruptions and eliminate them.'
                ),
                'related_features': ['focus_duration_avg']
            }
        elif focus_duration < 15:
            return {
                'id': 'focus_duration_short',
                'title': 'Short Focus Sessions',
                'priority': RecommendationPriority.HIGH,
                'trigger_condition': f'Average focus duration is {focus_duration:.1f} minutes (10-15 minutes)',
                'explanation': (
                    f'Your average focus sessions last {focus_duration:.1f} minutes. This is too '
                    'short for deep work. You\'re likely switching tasks or getting interrupted '
                    'before reaching a focused state, which reduces productivity.'
                ),
                'suggested_action': (
                    'Implement the Pomodoro technique: work in 25-minute focused blocks with '
                    '5-minute breaks. Minimize interruptions by turning off notifications and '
                    'using do-not-disturb mode. Build up your focus endurance gradually.'
                ),
                'related_features': ['focus_duration_avg']
            }
        elif focus_duration > 120:
            return {
                'id': 'focus_duration_very_long',
                'title': 'Very Long Focus Sessions',
                'priority': RecommendationPriority.MEDIUM,
                'trigger_condition': f'Average focus duration is {focus_duration:.1f} minutes (>120 minutes)',
                'explanation': (
                    f'Your average focus sessions last {focus_duration:.1f} minutes. While impressive, '
                    'sessions longer than 90-120 minutes often lead to diminishing returns and mental '
                    'exhaustion. Extended hyperfocus can cause burnout and reduce next-day performance.'
                ),
                'suggested_action': (
                    'Consider breaking long sessions into 90-minute blocks with 15-20 minute breaks. '
                    'Research shows 90 minutes is the optimal focus duration before performance '
                    'declines. Use breaks to recover: walk, hydrate, stretch, or do a quick mindfulness '
                    'exercise. This will maintain high performance throughout the day.'
                ),
                'related_features': ['focus_duration_avg']
            }
        elif focus_duration < 20:
            return {
                'id': 'focus_duration_low',
                'title': 'Below-Optimal Focus Duration',
                'priority': RecommendationPriority.MEDIUM,
                'trigger_condition': f'Average focus duration is {focus_duration:.1f} minutes (15-20 minutes)',
                'explanation': (
                    f'Your average focus sessions last {focus_duration:.1f} minutes. The optimal '
                    'range for deep work is 25-90 minutes. Your current duration is just below '
                    'the threshold for entering deep focus state.'
                ),
                'suggested_action': (
                    'Aim for 25-30 minute focus blocks. Use a timer to track sessions. Minimize '
                    'interruptions during these blocks to build up focus endurance.'
                ),
                'related_features': ['focus_duration_avg']
            }
        
        return None
    
    def _check_fragmentation(self, features: Dict[str, Optional[float]]) -> Optional[Dict]:
        """
        Check for session fragmentation patterns.
        
        TRIGGER: session_fragmentation_score > 0.6
        WHY IT MATTERS: High fragmentation indicates inconsistent, erratic work
        patterns. This prevents establishing productive routines and increases
        cognitive load from constant context switching.
        """
        fragmentation_score = features.get('session_fragmentation_score')
        
        if fragmentation_score is None:
            return None
        
        if fragmentation_score > 0.75:
            return {
                'id': 'fragmentation_very_high',
                'title': 'Very High Session Fragmentation',
                'priority': RecommendationPriority.HIGH,
                'trigger_condition': f'Fragmentation score is {fragmentation_score:.2f} (>0.75)',
                'explanation': (
                    f'Your work sessions are highly fragmented (score: {fragmentation_score:.2f}). '
                    'Your session lengths vary wildly, indicating inconsistent patterns and lack of '
                    'predictable routine. This fragmentation prevents you from establishing productive '
                    'work rhythms and increases cognitive load from constant adaptation.'
                ),
                'suggested_action': (
                    'Establish consistent work blocks: schedule the same types of work at the same '
                    'times each day. Use time-blocking to create predictable patterns. Start with '
                    '2-3 fixed blocks per day (e.g., "9-11 AM: Deep work", "2-4 PM: Meetings"). '
                    'Protect these blocks from interruptions. Consistency reduces decision fatigue '
                    'and improves focus.'
                ),
                'related_features': ['session_fragmentation_score']
            }
        elif fragmentation_score > 0.6:
            return {
                'id': 'fragmentation_high',
                'title': 'High Session Fragmentation',
                'priority': RecommendationPriority.MEDIUM,
                'trigger_condition': f'Fragmentation score is {fragmentation_score:.2f} (0.6-0.75)',
                'explanation': (
                    f'Your work sessions show high fragmentation (score: {fragmentation_score:.2f}). '
                    'Session lengths are inconsistent, which prevents establishing productive routines.'
                ),
                'suggested_action': (
                    'Create more consistent work patterns using time-blocking. Schedule regular '
                    'blocks for similar types of work. This will reduce fragmentation and improve '
                    'productivity over time.'
                ),
                'related_features': ['session_fragmentation_score']
            }
        
        return None
    
    def _check_burnout_risk(
        self,
        features: Dict[str, Optional[float]],
        confidence: float
    ) -> Optional[Dict]:
        """
        Check for overall burnout risk (combines ML prediction with feature analysis).
        
        TRIGGER: burnout_prediction == 1 AND confidence >= 0.6
        WHY IT MATTERS: ML identifies risk patterns, but we explain it through
        observable features to make it actionable.
        
        This is the HYBRID approach: ML flags risk, rules explain it.
        """
        # Identify which features are contributing most to burnout risk
        contributing_factors = []
        
        if features.get('late_night_work_ratio', 0) > 0.3:
            contributing_factors.append('late-night work patterns')
        
        if features.get('context_switch_rate', 0) > 7:
            contributing_factors.append('high task switching')
        
        if features.get('focus_duration_avg', 100) < 20:
            contributing_factors.append('fragmented focus sessions')
        
        if features.get('session_fragmentation_score', 0) > 0.6:
            contributing_factors.append('inconsistent work patterns')
        
        if not contributing_factors:
            contributing_factors.append('multiple behavioral patterns')
        
        factors_text = ', '.join(contributing_factors[:-1])
        if len(contributing_factors) > 1:
            factors_text += f', and {contributing_factors[-1]}'
        else:
            factors_text = contributing_factors[0]
        
        return {
            'id': 'burnout_risk_detected',
            'title': 'Burnout Risk Detected',
            'priority': RecommendationPriority.HIGH,
            'trigger_condition': f'Burnout risk prediction: HIGH (confidence: {confidence:.0%})',
            'explanation': (
                f'Based on your work patterns, you\'re showing signs of burnout risk. '
                f'Key contributing factors include: {factors_text}. These patterns, when '
                'sustained over time, lead to exhaustion, reduced performance, and health issues. '
                'Early intervention is crucial to prevent full burnout.'
            ),
            'suggested_action': (
                'Take immediate steps: 1) Set strict work boundaries (no work after cutoff time), '
                '2) Schedule regular breaks (at least one 15-minute break every 2 hours), '
                '3) Reduce task switching by implementing time-blocking, 4) Prioritize sleep '
                '(aim for 7-9 hours with consistent sleep schedule), 5) Consider discussing workload '
                'with your manager if unsustainable. If symptoms persist, consult a healthcare '
                'professional. Recovery requires consistent behavior changes over weeks, not days.'
            ),
            'related_features': list(features.keys())  # All features contribute to burnout risk
        }

