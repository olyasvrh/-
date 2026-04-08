from typing import Dict, List, Any, Optional
import random 

class QuestionValidator:
    
    @staticmethod
    def validate_question_data(data: Dict[str, Any]) -> Dict[str, str]:
        errors = {}
        if not data.get('text'):
            errors['text'] = 'Question text is required'
        
        answers = data.get('answers', [])
        if len(answers) < 2:
            errors['answers'] = 'At least 2 answers are required'
        
        return errors
    
    @staticmethod
    def validate_answers(answers: List[Dict]) -> Dict[str, str]:
        errors = {}
        for index, answer in enumerate(answers):
            if not answer.get('text'):
                errors[f"answer_{index}_text"] = f"Answer {index} text is required"
        return errors

class QuestionConverter:
    
    @staticmethod
    def to_dto(question: Dict[str, Any]) -> Dict[str, Any]:
        return {
            'id': question.get('id'),
            'quiz_id': question.get('quiz_id'),
            'text': question.get('text'),
            'type': question.get('type', 'single'),
            'order': question.get('order', 0),
            'answers': QuestionConverter.answers_to_dto(question.get('answers', []))
        }
    
    @staticmethod
    def answers_to_dto(answers: List[Dict]) -> List[Dict]:
        result = []
        for answer in answers:
            result.append({
                'id': answer.get('id'),
                'text': answer.get('text'),
                'character_id': answer.get('character_id'),
                'score': answer.get('score', 0),
                'image_url': answer.get('image_url')
            })
        return result
    
    @staticmethod
    def to_api_format(question: Dict[str, Any], question_number: int = 0) -> Dict[str, Any]:
        return {
            'question_number': question_number,
            'total_questions': 5,
            'id': question.get('id'),
            'text': question.get('text'),
            'type': question.get('type', 'single'),
            'hint': question.get('hint'),
            'image_url': question.get('image_url'),
            'answers': [
                {
                    'id': answer.get('id'),
                    'text': answer.get('text'),
                    'image_url': answer.get('image_url')
                }
                for answer in question.get('answers', [])
            ]
        }

class QuestionHelper:
    
    @staticmethod
    def shuffle_answers(answers: List[Dict]) -> List[Dict]:
        shuffled = answers.copy()
        random.shuffle(shuffled)
        return shuffled
    
    @staticmethod
    def calculate_answer_score(answer: Dict[str, Any], 
                               character_weights: Dict[int, int]) -> Dict[int, int]:
        scores = {}
        
        if answer.get('character_id'):
            scores[answer['character_id']] = answer.get('score', 10)
        elif answer.get('character_scores'):
            scores = answer['character_scores']
        elif character_weights:
            for char_id, weight in character_weights.items():
                scores[char_id] = weight
        
        return scores
    
    @staticmethod
    def get_sample_questions() -> List[Dict]:
        return [
            {
                'id': 1,
                'text': 'Як ти проводиш вільний час?',
                'type': 'single',
                'hint': 'Обери те, що тобі найближче',
                'answers': [
                    {'id': 1, 'text': 'Читаю книгу в затишному куточку', 'character_id': 1, 'score': 10},
                    {'id': 2, 'text': 'Пригодницька подорож з друзями', 'character_id': 2, 'score': 10},
                    {'id': 3, 'text': 'Допомагаю іншим і піклуюся про близьких', 'character_id': 3, 'score': 10},
                    {'id': 4, 'text': 'Розгадую загадки та вивчаю нове', 'character_id': 4, 'score': 10}
                ]
            },
            {
                'id': 2,
                'text': 'Яка твоя найсильніша риса?',
                'type': 'single',
                'answers': [
                    {'id': 5, 'text': 'Мудрість і терпіння', 'character_id': 1, 'score': 10},
                    {'id': 6, 'text': 'Сміливість і відвага', 'character_id': 2, 'score': 10},
                    {'id': 7, 'text': 'Доброта і співчуття', 'character_id': 3, 'score': 10},
                    {'id': 8, 'text': 'Допитливість і кмітливість', 'character_id': 4, 'score': 10}
                ]
            },
            {
                'id': 3,
                'text': 'Що для тебе найважливіше у житті?',
                'type': 'single',
                'answers': [
                    {'id': 9, 'text': 'Знання та саморозвиток', 'character_id': 1, 'score': 10},
                    {'id': 10, 'text': 'Свобода та пригоди', 'character_id': 2, 'score': 10},
                    {'id': 11, 'text': 'Родина та друзі', 'character_id': 3, 'score': 10},
                    {'id': 12, 'text': 'Справедливість та істина', 'character_id': 4, 'score': 10}
                ]
            },
            {
                'id': 4,
                'text': 'Як ти реагуєш на труднощі?',
                'type': 'single',
                'answers': [
                    {'id': 13, 'text': 'Аналізую ситуацію і шукаю рішення', 'character_id': 1, 'score': 10},
                    {'id': 14, 'text': 'Дію рішуче і швидко', 'character_id': 2, 'score': 10},
                    {'id': 15, 'text': 'Шукаю підтримки у близьких', 'character_id': 3, 'score': 10},
                    {'id': 16, 'text': 'Вивчаю проблему з усіх боків', 'character_id': 4, 'score': 10}
                ]
            },
            {
                'id': 5,
                'text': 'Який книжковий жанр тобі найближчий?',
                'type': 'single',
                'answers': [
                    {'id': 17, 'text': 'Філософська література', 'character_id': 1, 'score': 10},
                    {'id': 18, 'text': 'Пригодницький роман', 'character_id': 2, 'score': 10},
                    {'id': 19, 'text': 'Сімейна сага', 'character_id': 3, 'score': 10},
                    {'id': 20, 'text': 'Детектив або фантастика', 'character_id': 4, 'score': 10}
                ]
            }
        ]
    
    @staticmethod
    def get_question_by_id(question_id: int, questions: List[Dict]) -> Optional[Dict]:
        for question in questions:
            if question['id'] == question_id:
                return question
        return None