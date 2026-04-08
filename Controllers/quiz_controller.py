"""
Контролер для тест-вікторини "Хто ти з книжкових персонажів"
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime
from typing import Dict, List, Any, Optional

# Імпорти з бізнес-логіки (Services)
from Services.Quiz._bl import QuizValidator, QuizConverter, QuizHelper
from Services.Question._bl import QuestionConverter, QuestionHelper
from Services.Result._bl import ResultHelper, ResultConverter
from Services.Character._bl import CharacterHelper

# Створюємо router
router = APIRouter(prefix="/api/quiz", tags=["Quiz"])

# Тимчасове сховище (в реальному проекті використовуйте БД)
quiz_sessions: Dict[str, Dict[str, Any]] = {}
user_answers: Dict[str, List[Dict[str, Any]]] = {}


# ==================== ЕНДПОІНТИ ====================

@router.post("/start")
async def start_quiz(user_id: int, quiz_id: int = 1):
    """
    Початок тесту
    - Створює сесію
    - Повертає перше питання
    """
    
    # Отримуємо питання (в реальному проекті з БД)
    questions = QuestionHelper.get_sample_questions()
    
    # Валідація
    errors = QuizValidator.validate_start_data({
        'user_id': user_id,
        'quiz_id': quiz_id
    })
    
    if errors:
        raise HTTPException(status_code=422, detail=errors)
    
    # Генеруємо унікальний ID сесії
    session_id = QuizHelper.generate_session_id()
    
    # Зберігаємо сесію
    quiz_sessions[session_id] = {
        'id': session_id,
        'user_id': user_id,
        'quiz_id': quiz_id,
        'status': 'in_progress',
        'answered_count': 0,
        'total_questions': len(questions),
        'questions': questions,
        'started_at': datetime.now().isoformat()
    }
    
    # Ініціалізуємо зберігання відповідей
    user_answers[session_id] = []
    
    # Отримуємо перше питання
    first_question = questions[0]
    
    # Конвертуємо для відповіді
    question_data = QuestionConverter.to_api_format(
        first_question,
        question_number=1,
        total_questions=len(questions)
    )
    
    # Розраховуємо прогрес
    progress = QuizHelper.calculate_progress(0, len(questions))
    
    return {
        'success': True,
        'session_id': session_id,
        'quiz': QuizConverter.to_dto({
            'id': quiz_id,
            'title': 'Хто ти з книжкових персонажів?',
            'description': 'Пройди тест з 5 питань і дізнайся, який книжковий герой тобі найближче!',
            'total_questions': len(questions)
        }),
        'current_question': question_data,
        'progress': progress
    }


@router.post("/answer")
async def submit_answer(
    session_id: str,
    question_id: int,
    answer_id: int
):
    """
    Відправка відповіді на питання
    - Зберігає відповідь
    - Повертає наступне питання або результат
    """
    
    # Перевіряємо існування сесії
    session = quiz_sessions.get(session_id)
    if not session:
        raise HTTPException(
            status_code=404,
            detail={"error": "Session not found", "message": "Сесію не знайдено"}
        )
    
    # Перевіряємо статус сесії
    if session['status'] != 'in_progress':
        raise HTTPException(
            status_code=400,
            detail={"error": "Quiz completed", "message": "Тест вже завершено"}
        )
    
    questions = session['questions']
    
    # Знаходимо питання
    question = QuestionHelper.get_question_by_id(question_id, questions)
    if not question:
        raise HTTPException(
            status_code=404,
            detail={"error": "Question not found", "message": "Питання не знайдено"}
        )
    
    # Знаходимо відповідь
    answer = next((a for a in question['answers'] if a['id'] == answer_id), None)
    if not answer:
        raise HTTPException(
            status_code=404,
            detail={"error": "Answer not found", "message": "Відповідь не знайдено"}
        )
    
    # Перевіряємо чи не відповідав вже на це питання
    already_answered = any(
        a['question_id'] == question_id for a in user_answers[session_id]
    )
    
    if already_answered:
        raise HTTPException(
            status_code=400,
            detail={"error": "Already answered", "message": "Ви вже відповіли на це питання"}
        )
    
    # Зберігаємо відповідь
    user_answers[session_id].append({
        'question_id': question_id,
        'question_number': session['answered_count'] + 1,
        'answer_id': answer_id,
        'answer_text': answer['text'],
        'character_id': answer.get('character_id'),
        'score': answer.get('score', 0)
    })
    
    # Оновлюємо лічильник відповідей
    session['answered_count'] += 1
    
    # Перевіряємо чи тест завершено
    if QuizValidator.is_quiz_completed(
        session['answered_count'],
        session['total_questions']
    ):
        # Повертаємо результат
        return await complete_quiz(session_id)
    
    # Отримуємо наступне питання
    answered_ids = [a['question_id'] for a in user_answers[session_id]]
    next_question = QuizHelper.get_next_question(questions, answered_ids)
    
    if not next_question:
        # Якщо чомусь немає наступного питання, завершуємо тест
        return await complete_quiz(session_id)
    
    # Номер поточного питання
    question_number = QuizHelper.get_question_number(next_question['id'], questions)
    
    # Розраховуємо прогрес
    progress = QuizHelper.calculate_progress(
        session['answered_count'],
        session['total_questions']
    )
    
    # Конвертуємо питання для відповіді
    question_data = QuestionConverter.to_api_format(
        next_question,
        question_number=question_number,
        total_questions=session['total_questions']
    )
    
    return {
        'success': True,
        'session_id': session_id,
        'answered_count': session['answered_count'],
        'total_questions': session['total_questions'],
        'progress': progress,
        'next_question': question_data
    }


@router.get("/session/{session_id}")
async def get_session_status(session_id: str):
    """
    Отримання статусу сесії
    - Для відновлення тесту після перезавантаження
    """
    
    session = quiz_sessions.get(session_id)
    if not session:
        raise HTTPException(
            status_code=404,
            detail={"error": "Session not found", "message": "Сесію не знайдено"}
        )
    
    # Якщо тест завершено
    if session['status'] == 'completed':
        # Отримуємо збережений результат
        result = session.get('result')
        if result:
            return {
                'success': True,
                'status': 'completed',
                'result': result
            }
    
    # Якщо тест в процесі
    if session['status'] == 'in_progress':
        answered_ids = [a['question_id'] for a in user_answers.get(session_id, [])]
        questions = session['questions']
        
        # Знаходимо поточне питання
        current_question = QuizHelper.get_next_question(questions, answered_ids)
        question_number = QuizHelper.get_question_number(
            current_question['id'], questions
        ) if current_question else 0
        
        progress = QuizHelper.calculate_progress(
            session['answered_count'],
            session['total_questions']
        )
        
        return {
            'success': True,
            'status': 'in_progress',
            'session_id': session_id,
            'answered_count': session['answered_count'],
            'total_questions': session['total_questions'],
            'progress': progress,
            'current_question': QuestionConverter.to_api_format(
                current_question,
                question_number=question_number,
                total_questions=session['total_questions']
            ) if current_question else None
        }
    
    return {
        'success': True,
        'status': session['status']
    }


@router.get("/result/{session_id}")
async def get_result(session_id: str):
    """
    Отримання результату завершеного тесту
    """
    
    session = quiz_sessions.get(session_id)
    if not session:
        raise HTTPException(
            status_code=404,
            detail={"error": "Session not found", "message": "Сесію не знайдено"}
        )
    
    if session['status'] != 'completed':
        raise HTTPException(
            status_code=400,
            detail={"error": "Quiz not completed", "message": "Тест ще не завершено"}
        )
    
    result = session.get('result')
    if not result:
        raise HTTPException(
            status_code=404,
            detail={"error": "Result not found", "message": "Результат не знайдено"}
        )
    
    return {
        'success': True,
        'result': result
    }


# ==================== ДОПОМІЖНІ ФУНКЦІЇ ====================

async def complete_quiz(session_id: str) -> Dict[str, Any]:
    """
    Завершення тесту та розрахунок результату
    """
    
    session = quiz_sessions.get(session_id)
    answers = user_answers.get(session_id, [])
    questions = session['questions']
    
    if not answers or len(answers) != session['total_questions']:
        # Якщо немає всіх відповідей, не завершуємо
        return {
            'success': False,
            'message': 'Not all questions answered'
        }
    
    # Агрегуємо бали по персонажах
    character_scores = ResultHelper.aggregate_character_scores(answers)
    
    # Визначаємо персонажа з найбільшою кількістю балів
    result = ResultHelper.determine_character_by_scores(character_scores)
    
    # Отримуємо інформацію про персонажа
    characters = CharacterHelper.get_sample_characters()
    character = next(
        (c for c in characters if c['id'] == result['id']),
        None
    )
    
    if not character:
        character = {
            'id': 0,
            'name': 'Книжковий мандрівник',
            'description': 'Ти унікальний читач, який поєднує риси різних персонажів!',
            'book_title': 'Різні книги',
            'image_url': None,
            'quote': 'Читання - це подорож у незвідані світи.'
        }
    
    # Розраховуємо відсоток
    max_score = session['total_questions'] * 10 
    percentage = ResultHelper.calculate_percentage(result['score'], max_score)
    
    result_data = {
        'session_id': session_id,
        'character_id': result['id'],
        'character_name': character['name'],
        'character_image': character.get('image_url'),
        'total_score': result['score'],
        'max_score': max_score,
        'percentage': percentage,
        'answers_summary': answers
    }
    final_result = ResultConverter.to_quiz_result(
        result_data,
        character,
        answers,
        questions
    )
    
    session['status'] = 'completed'
    session['result'] = final_result
    session['completed_at'] = datetime.now().isoformat()
    
    return {
        'success': True,
        'session_id': session_id,
        'result': final_result
    }