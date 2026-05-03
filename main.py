import unittest
import os
import json
from book_tracker import BookTracker, Book

class TestBookTracker(unittest.TestCase):
    
    def setUp(self):
        """Подготовка перед каждым тестом"""
        self.test_file = "test_books.json"
        self.tracker = BookTracker(self.test_file)
    
    def tearDown(self):
        """Очистка после каждого теста"""
        if os.path.exists(self.test_file):
            os.remove(self.test_file)
    
    # ========== ПОЗИТИВНЫЕ ТЕСТЫ ==========
    def test_add_book_success(self):
        """Тест: успешное добавление книги"""
        book = self.tracker.add_book("Война и мир", "Толстой", "Роман", 1225)
        self.assertEqual(book.title, "Война и мир")
        self.assertEqual(len(self.tracker.books), 1)
    
    def test_add_book_min_pages(self):
        """Граничный тест: минимальное количество страниц (1)"""
        book = self.tracker.add_book("Мини", "Автор", "Жанр", 1)
        self.assertEqual(book.pages, 1)
    
    def test_add_book_max_pages(self):
        """Граничный тест: максимальное количество страниц (10000)"""
        book = self.tracker.add_book("Макси", "Автор", "Жанр", 10000)
        self.assertEqual(book.pages, 10000)
    
    def test_add_book_max_title_length(self):
        """Граничный тест: максимальная длина названия (200)"""
        long_title = "A" * 200
        book = self.tracker.add_book(long_title, "Автор", "Жанр", 100)
        self.assertEqual(len(book.title), 200)
    
    # ========== НЕГАТИВНЫЕ ТЕСТЫ ==========
    def test_add_book_empty_title(self):
        """Негативный тест: пустое название"""
        with self.assertRaises(ValueError) as context:
            self.tracker.add_book("", "Автор", "Жанр", 100)
        self.assertIn("Название книги не может быть пустым", str(context.exception))
    
    def test_add_book_empty_author(self):
        """Негативный тест: пустой автор"""
        with self.assertRaises(ValueError) as context:
            self.tracker.add_book("Книга", "", "Жанр", 100)
        self.assertIn("Имя автора не может быть пустым", str(context.exception))
    
    def test_add_book_empty_genre(self):
        """Негативный тест: пустой жанр"""
        with self.assertRaises(ValueError) as context:
            self.tracker.add_book("Книга", "Автор", "", 100)
        self.assertIn("Жанр не может быть пустым", str(context.exception))
    
    def test_add_book_negative_pages(self):
        """Негативный тест: отрицательное количество страниц"""
        with self.assertRaises(ValueError) as context:
            self.tracker.add_book("Книга", "Автор", "Жанр", -10)
        self.assertIn("положительным числом", str(context.exception))
    
    def test_add_book_zero_pages(self):
        """Негативный тест: ноль страниц"""
        with self.assertRaises(ValueError) as context:
            self.tracker.add_book("Книга", "Автор", "Жанр", 0)
        self.assertIn("положительным числом", str(context.exception))
    
    def test_add_book_too_many_pages(self):
        """Негативный тест: превышение максимума страниц"""
        with self.assertRaises(ValueError) as context:
            self.tracker.add_book("Книга", "Автор", "Жанр", 10001)
        self.assertIn("не может превышать 10000", str(context.exception))
    
    def test_add_book_duplicate(self):
        """Негативный тест: дубликат книги"""
        self.tracker.add_book("Уникальная", "Автор", "Жанр", 300)
        with self.assertRaises(ValueError) as context:
            self.tracker.add_book("Уникальная", "Автор", "Жанр", 300)
        self.assertIn("уже есть в списке", str(context.exception))
    
    def test_add_book_title_too_long(self):
        """Негативный тест: слишком длинное название"""
        with self.assertRaises(ValueError) as context:
            self.tracker.add_book("A" * 201, "Автор", "Жанр", 100)
        self.assertIn("превышать 200 символов", str(context.exception))
    
    # ========== ТЕСТЫ ФИЛЬТРАЦИИ ==========
    def test_filter_by_genre(self):
        """Тест: фильтрация по жанру"""
        self.tracker.add_book("Книга1", "Автор1", "Фантастика", 300)
        self.tracker.add_book("Книга2", "Автор2", "Детектив", 250)
        self.tracker.add_book("Книга3", "Автор3", "Фантастика", 400)
        
        result = self.tracker.filter_by_genre("Фантастика")
        self.assertEqual(len(result), 2)
    
    def test_filter_by_genre_case_insensitive(self):
        """Тест: фильтрация по жанру (регистронезависимо)"""
        self.tracker.add_book("Книга", "Автор", "Фантастика", 300)
        
        result1 = self.tracker.filter_by_genre("ФАНТАСТИКА")
        result2 = self.tracker.filter_by_genre("фантастика")
        
        self.assertEqual(len(result1), 1)
        self.assertEqual(len(result2), 1)
    
    def test_filter_by_pages(self):
        """Тест: фильтрация по страницам (больше указанного)"""
        self.tracker.add_book("Малая", "Автор1", "Жанр", 150)
        self.tracker.add_book("Средняя", "Автор2", "Жанр", 200)
        self.tracker.add_book("Большая", "Автор3", "Жанр", 450)
        
        result = self.tracker.filter_by_pages(200)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].title, "Большая")
    
    def test_filter_by_pages_boundary(self):
        """Тест: фильтрация по страницам (граничное значение)"""
        self.tracker.add_book("Книга", "Автор", "Жанр", 200)
        
        result = self.tracker.filter_by_pages(200)
        self.assertEqual(len(result), 0)  # 200 не больше 200
    
    def test_filter_by_genre_all(self):
        """Тест: фильтр 'Все' возвращает все книги"""
        self.tracker.add_book("Книга1", "Автор1", "Фантастика", 300)
        self.tracker.add_book("Книга2", "Автор2", "Детектив", 250)
        
        result = self.tracker.filter_by_genre("Все")
        self.assertEqual(len(result), 2)
    
    # ========== ТЕСТЫ СОХРАНЕНИЯ И ЗАГРУЗКИ ==========
    def test_save_and_load(self):
        """Тест: сохранение и загрузка из JSON"""
        self.tracker.add_book("Тест", "Автор", "Жанр", 100)
        self.tracker.save()
        
        new_tracker = BookTracker(self.test_file)
        self.assertEqual(len(new_tracker.books), 1)
        self.assertEqual(new_tracker.books[0].title, "Тест")
    
    def test_load_empty_file(self):
        """Тест: загрузка из несуществующего файла"""
        tracker = BookTracker("nonexistent.json")
        self.assertEqual(len(tracker.books), 0)
    
    def test_load_corrupted_json(self):
        """Тест: загрузка из повреждённого JSON"""
        with open(self.test_file, 'w', encoding='utf-8') as f:
            f.write("{this is not valid json}")
        
        tracker = BookTracker(self.test_file)
        self.assertEqual(len(tracker.books), 0)  # Должен вернуть пустой список
    
    # ========== ТЕСТЫ СТАТИСТИКИ ==========
    def test_get_statistics_empty(self):
        """Тест: статистика для пустой библиотеки"""
        stats = self.tracker.get_statistics()
        self.assertEqual(stats['total'], 0)
        self.assertEqual(stats['avg_pages'], 0)
        self.assertEqual(stats['min_pages'], 0)
        self.assertEqual(stats['max_pages'], 0)
        self.assertEqual(stats['unique_genres'], 0)
    
    def test_get_statistics_with_books(self):
        """Тест: статистика с книгами"""
        self.tracker.add_book("Книга1", "Автор1", "Фантастика", 100)
        self.tracker.add_book("Книга2", "Автор2", "Детектив", 300)
        self.tracker.add_book("Книга3", "Автор3", "Фантастика", 200)
        
        stats = self.tracker.get_statistics()
        self.assertEqual(stats['total'], 3)
        self.assertEqual(stats['avg_pages'], 200)  # (100+300+200)/3 = 200
        self.assertEqual(stats['min_pages'], 100)
        self.assertEqual(stats['max_pages'], 300)
        self.assertEqual(stats['unique_genres'], 2)
    
    def test_get_unique_genres(self):
        """Тест: получение уникальных жанров"""
        self.tracker.add_book("Книга1", "Автор1", "Фантастика", 100)
        self.tracker.add_book("Книга2", "Автор2", "Детектив", 200)
        self.tracker.add_book("Книга3", "Автор3", "Фантастика", 300)
        
        genres = self.tracker.get_unique_genres()
        self.assertEqual(len(genres), 2)
        self.assertIn("Фантастика", genres)
        self.assertIn("Детектив", genres)
    
    # ========== ТЕСТЫ УДАЛЕНИЯ ==========
    def test_delete_book_success(self):
        """Тест: успешное удаление книги"""
        self.tracker.add_book("Книга", "Автор", "Жанр", 100)
        self.assertEqual(len(self.tracker.books), 1)
        
        result = self.tracker.delete_book(0)
        self.assertTrue(result)
        self.assertEqual(len(self.tracker.books), 0)
    
    def test_delete_book_invalid_index(self):
        """Тест: удаление по неверному индексу"""
        result = self.tracker.delete_book(999)
        self.assertFalse(result)
    
    def test_delete_book_saves_to_file(self):
        """Тест: удаление сохраняет изменения в файл"""
        self.tracker.add_book("Книга", "Автор", "Жанр", 100)
        self.tracker.delete_book(0)
        
        new_tracker = BookTracker(self.test_file)
        self.assertEqual(len(new_tracker.books), 0)


if __name__ == "__main__":
    unittest.main()