from typing import Dict, List, Optional

characters_db: List[Dict] = [
    {
        'id': 1,
        'name': 'Гендальф',
        'book_title': 'Володар перснів',
        'description': 'Мудрий чарівник, терплячий і розважливий',
        'quote': 'Навіть найменша людина може змінити хід майбутнього',
        'image_url': '/images/gandalf.jpg',
        'traits': ['мудрість', 'терпіння']
    },
    {
        'id': 2,
        'name': 'Арагорн',
        'book_title': 'Володар перснів',
        'description': 'Сміливий воїн та лідер',
        'quote': 'Не завжди сила вирішує долю',
        'image_url': '/images/aragorn.jpg',
        'traits': ['сміливість', 'лідерство']
    },
    {
        'id': 3,
        'name': 'Сем',
        'book_title': 'Володар перснів',
        'description': 'Вірний друг, добрий і відданий',
        'quote': 'Я не можу нести Перстень, але я можу нести тебе',
        'image_url': '/images/sam.jpg',
        'traits': ['вірність', 'доброта']
    },
    {
        'id': 4,
        'name': 'Ерміона',
        'book_title': 'Гаррі Поттер',
        'description': 'Найрозумніша відьма, допитлива і розсудлива',
        'quote': 'Книги! І розум!',
        'image_url': '/images/hermione.jpg',
        'traits': ['розум', 'старанність']
    }
]

class CharacterValidator:
    @staticmethod
    def validate_character(data: Dict) -> Dict[str, str]:
        errors = {}
        if not data.get('name'):
            errors['name'] = 'Name is required'
        if not data.get('book_title'):
            errors['book_title'] = 'Book title is required'
        return errors

class CharacterConverter:
    @staticmethod
    def to_dto(character: Dict) -> Dict:
        return {
            'id': character.get('id'),
            'name': character.get('name'),
            'book_title': character.get('book_title'),
            'description': character.get('description'),
            'quote': character.get('quote'),
            'image_url': character.get('image_url')
        }
    
    @staticmethod
    def to_result_format(character: Dict, percentage: float) -> Dict:
        return {
            'character': CharacterConverter.to_dto(character),
            'percentage': percentage,
            'description': CharacterHelper.get_personalized_description(character, percentage)
        }
    
class CharacterHelper:
    @staticmethod
    def get_all_characters() -> List[Dict]:
        return characters_db.copy()
    
    @staticmethod
    def get_character_by_id(char_id: int) -> Optional[Dict]:
        for c in characters_db:
            if c['id'] == char_id:
                return c
        return None
    
    @staticmethod
    def get_character_by_name(name: str) -> Optional[Dict]:
        for c in characters_db:
            if c['name'].lower() == name.lower():
                return c
        return None
    
    @staticmethod
    def get_personalized_description(character: Dict, percentage: float) -> str:
        name = character['name']
        if percentage >= 80:
            return f"Ви справжній {name}! {character['description']}"
        elif percentage >= 50:
            return f"Ви багато в чому схожі на {name}. {character['description']}"
        else:
            return f"У вас є риси {name}, але ви унікальні. {character['description']}"

class CharacterService:
    @staticmethod
    def create_character(data: Dict) -> Dict:
        new_id = len(characters_db) + 1
        character = {'id': new_id, **data}
        characters_db.append(character)
        return character
    
    @staticmethod
    def get_all() -> List[Dict]:
        return characters_db
    
    @staticmethod
    def get_by_id(char_id: int) -> Optional[Dict]:
        return CharacterHelper.get_character_by_id(char_id)
    
    @staticmethod
    def update_character(char_id: int, data: Dict) -> Optional[Dict]:
        for i, c in enumerate(characters_db):
            if c['id'] == char_id:
                characters_db[i].update(data)
                return characters_db[i]
        return None
    
    @staticmethod
    def delete_character(char_id: int) -> bool:
        for i, c in enumerate(characters_db):
            if c['id'] == char_id:
                characters_db.pop(i)
                return True
        return False