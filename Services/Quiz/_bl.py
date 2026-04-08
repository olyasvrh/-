from typing import Dict, List, Any, Optional
from datetime import datetime
import json
import uuid

class QuizValidator:
    
    @staticmethod
    def validate_start_data(data: Dict[str, Any]) -> Dict[str, str]:
        errors = {}
        if not data.get('user_id'):
            errors['user_id'] = 'User ID is required'
        if not data.get('quiz_id'):
            errors['quiz_id'] = 'Quiz ID is required'
        return errors
    
    @staticmethod
    def validate_answer(data: Dict[str, Any]) -> Dict[str, str]:
        errors = {}
        if not data.get('session_id'):
            errors['session_id'] = 'Session ID is required'
        if not data.get('question_id'):
            errors['question_id'] = 'Question ID is required'
        if 'answer_id' not in data and 'answer_value' not in data:
            errors['answer'] = 'Answer is required'
        return errors
    
    @staticmethod
    def is_quiz_completed(answered_count: int, total_questions: int) -> bool:
        return answered_count >= total_questions

class QuizConverter:
    
    @staticmethod
    def to_dto(quiz: Dict[str, Any]) -> Dict[str, Any]:
        return {
            'id': quiz.get('id'),
            'title': quiz.get('title'),
            'description': quiz.get('description'),
            'total_questions': quiz.get('total_questions', 5),
            'time_limit': quiz.get('time_limit'),
            'created_at': quiz.get('created_at', datetime.now().isoformat())
        }
    
    @staticmethod
    def session_to_array(session: Dict[str, Any], 
                         current_question: Optional[Dict] = None) -> Dict[str, Any]:
        result = {
            'session_id': session.get('id'),
            'user_id': session.get('user_id'),
            'quiz_id': session.get('quiz_id'),
            'status': session.get('status'),
            'answered_count': session.get('answered_count', 0),
            'total_questions': session.get('total_questions', 5),
            'progress': QuizHelper.calculate_progress(
                session.get('answered_count', 0), 
                session.get('total_questions', 5)
            ),
            'started_at': session.get('started_at')
        }
        
        if current_question:
            result['current_question'] = current_question
        
        return result
    
    @staticmethod
    def answers_to_json(answers: List[Dict]) -> str:
        return json.dumps(answers, ensure_ascii=False)
    
    @staticmethod
    def json_to_answers(json_str: str) -> List[Dict]:
        return json.loads(json_str) if json_str else []

class QuizHelper:
    
    @staticmethod
    def generate_session_id() -> str:
        return f"quiz_{uuid.uuid4().hex[:8]}"
    
    @staticmethod
    def calculate_progress(answered: int, total: int) -> float:
        if total == 0:
            return 0.0
        return round((answered / total) * 100, 2)
    
    @staticmethod
    def can_resume_quiz(status: str, expires_at: Optional[str] = None) -> bool:
        if status != 'in_progress':
            return False
        if expires_at:
            if datetime.fromisoformat(expires_at) < datetime.now():
                return False
        return True
    
    @staticmethod
    def get_next_question(questions: List[Dict], answered_ids: List[int]) -> Optional[Dict]:
        for question in questions:
            if question['id'] not in answered_ids:
                return question
        return None
    
    @staticmethod
    def get_question_number(question_id: int, questions: List[Dict]) -> int:
        for i, q in enumerate(questions, 1):
            if q['id'] == question_id:
                return i
        return 0