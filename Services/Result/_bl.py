from typing import Dict, List, Any, Optional
from datetime import datetime
from collections import defaultdict

class ResultValidator:
    
    @staticmethod
    def validate_result_data(data: Dict[str, Any]) -> Dict[str, str]:
        errors = {}
        if not data.get('session_id'):
            errors['session_id'] = 'Session ID is required'
        if not data.get('character_id'):
            errors['character_id'] = 'Character ID is required'
        return errors
    
    @staticmethod
    def is_valid_result(result: Dict[str, Any]) -> bool:
        return 'character_id' in result and 'total_score' in result

class ResultConverter:
    """Конвертери для результатів"""
    
    @staticmethod
    def to_dto(result: Dict[str, Any]) -> Dict[str, Any]:
        return {
            'id': result.get('id'),
            'session_id': result.get('session_id'),
            'character_id': result.get('character_id'),
            'character_name': result.get('character_name'),
            'character_image': result.get('character_image'),
            'total_score': result.get('total_score'),
            'max_score': result.get('max_score', 50),
            'percentage': result.get('percentage'),
            'answers_summary': result.get('answers_summary', []),
            'created_at': result.get('created_at', datetime.now().isoformat())
        }
    
    @staticmethod
    def to_quiz_result(result: Dict[str, Any], 
                       character: Dict[str, Any],
                       answers: List[Dict],
                       questions: List[Dict]) -> Dict[str, Any]:
        correct_count = sum(1 for a in answers if a.get('is_correct', False))
        
        return {
            'result': {
                'character': {
                    'id': character.get('id'),
                    'name': character.get('name'),
                    'description': character.get('description'),
                    'image_url': character.get('image_url'),
                    'book_title': character.get('book_title'),
                    'quote': character.get('quote')
                },
                'score': result.get('total_score'),
                'max_score': result.get('max_score', 50),
                'percentage': result.get('percentage'),
                'level': ResultHelper.get_result_level(result.get('percentage', 0))
            },
            'statistics': {
                'total_questions': len(questions),
                'answered_count': len(answers),
                'correct_answers': correct_count,
                'accuracy': round((correct_count / len(questions)) * 100, 2) if questions else 0
            },
            'answers_detail': [
                {
                    'question_number': i + 1,
                    'question_text': q.get('text'),
                    'user_answer': next((a.get('answer_text') for a in answers if a.get('question_id') == q.get('id')), None),
                    'correct_answer': q.get('correct_answer_text'),
                    'is_correct': next((a.get('is_correct', False) for a in answers if a.get('question_id') == q.get('id')), False),
                    'points_earned': next((a.get('points', 0) for a in answers if a.get('question_id') == q.get('id')), 0)
                }
                for i, q in enumerate(questions)
            ]
        }
    
    @staticmethod
    def history_to_array(results: List[Dict]) -> List[Dict]:
        return [
            {
                'id': r.get('id'),
                'character': r.get('character_name'),
                'date': r.get('created_at'),
                'score': r.get('total_score'),
                'percentage': r.get('percentage')
            }
            for r in results
        ]

class ResultHelper:
    
    @staticmethod
    def calculate_percentage(score: int, max_score: int) -> float:
        if max_score == 0:
            return 0.0
        return round((score / max_score) * 100, 2)
    
    @staticmethod
    def determine_character_by_scores(character_scores: Dict[int, int]) -> Dict[str, Any]:
        if not character_scores:
            return {'id': None, 'score': 0}
        
        max_score = max(character_scores.values())
        character_id = max(character_scores, key=character_scores.get)
        
        return {
            'id': character_id,
            'score': max_score,
            'all_scores': character_scores
        }
    
    @staticmethod
    def aggregate_character_scores(answers: List[Dict]) -> Dict[int, int]:
        scores = defaultdict(int)
        for answer in answers:
            if answer.get('character_id'):
                scores[answer['character_id']] += answer.get('score', 0)
            elif answer.get('character_scores'):
                for char_id, score in answer['character_scores'].items():
                    scores[char_id] += score
        return dict(scores)
    
    @staticmethod
    def sum_scores(scores: List[int]) -> int:
        return sum(scores)
    
    @staticmethod
    def get_result_level(percentage: float) -> str:
        if percentage >= 80:
            return 'excellent'
        if percentage >= 60:
            return 'good'
        if percentage >= 40:
            return 'average'
        return 'poor'
    
    @staticmethod
    def get_result_description(level: str, character_name: str) -> str:
        """Опис результату залежно від рівня"""
        descriptions = {
            'excellent': f"Вітаю! Ти справжній {character_name}! Твій характер повністю збігається з цим персонажем.",
            'good': f"Ти дуже схожий на {character_name}! У вас багато спільних рис.",
            'average': f"У тобі є риси {character_name}, але ти маєш і свою унікальність.",
            'poor': f"Ти трохи схожий на {character_name}, але, можливо, тобі ближчий інший персонаж."
        }
        return descriptions.get(level, f"Твій персонаж - {character_name}!")