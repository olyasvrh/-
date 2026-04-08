class BookRepository:
    def __init__(self):
        # 1. Основна база даних персонажів (Character Data)
        self._characters = [
            {"id": 1, "name": "Шерлок Холмс", "min_score": 20, "max_score": 100, "archetype": "The Sage"},
            {"id": 2, "name": "Доктор Ватсон", "min_score": 10, "max_score": 19, "archetype": "The Caregiver"},
            {"id": 3, "name": "Маленький Принц", "min_score": 0, "max_score": 9, "archetype": "The Innocent"}
        ]
        
        # 2. База цитат для запиту №10
        self._quotes = {
            1: "Елементарно, мій любий Ватсоне!",
            2: "Немає нічого сильнішого за дружбу.",
            3: "Ми відповідальні за тих, кого приручили."
        }

    # --- МЕТОДИ ДЛЯ ТЕСТУ (QUIZ) ---

    def get_character_by_score(self, score: int):
        """Шукає персонажа за сумою балів (використовується в BusinessLogic)"""
        for char in self._characters:
            if char["min_score"] <= score <= char["max_score"]:
                return char["name"]
        return "Таємничий герой"

    # --- МЕТОДИ ПІДТРИМКИ 15 ЗАПИТІВ AI_CONTROLLER ---

    def get_character_details(self, char_id: int):
        """Повертає повну інформацію про героя (для запитів 7, 9)"""
        return next((c for c in self._characters if c["id"] == char_id), None)

    def get_quote_by_char_id(self, char_id: int):
        """Отримує цитату для запиту №10"""
        return self._quotes.get(char_id, "Слова зайві...")

    def get_all_characters(self):
        """Повертає список усіх імен героїв (для запиту №8, 14)"""
        return [c["name"] for c in self._characters]

    def clear_user_history_in_db(self, user_id: int):
        """Симуляція видалення даних із БД (для запиту №5)"""
        print(f"[Database] Історію користувача {user_id} видалено.")
        return True