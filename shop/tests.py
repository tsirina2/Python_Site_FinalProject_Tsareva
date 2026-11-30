import logging
from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import Ad

# Настраиваем логирование (как в примере из задания)
# Файл app.log создастся в корневой папке проекта (там, где manage.py)
logging.basicConfig(
    filename='app.log',
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


class TestAddAdToDatabase(TestCase):

    def setUp(self):
        """Подготовка тестовых данных перед каждым тестом."""
        logging.info("--- Запуск setUp: подготовка тестовых данных ---")

        self.fake_image = SimpleUploadedFile(
            name='test_image.jpg',
            content=b'fake_image_content',
            content_type='image/jpeg'
        )

        self.valid_ad_data = {
            "title": "Продам ноутбук",
            "description": "Отличное состояние, 16GB RAM",
            "image": self.fake_image
        }

    def test_add_ad_to_database(self):
        """Тестируем, что объявление успешно добавляется в БД."""
        logging.info("Запуск теста: test_add_ad_to_database")
        logging.debug(f"Переданные данные: {self.valid_ad_data['title']}")

        try:
            # Вызываем метод создания записи в БД
            ad = Ad.objects.create(**self.valid_ad_data)
            logging.debug(f"Объявление создано с ID: {ad.id}")

            # Проверяем, что в базе теперь ровно 1 объявление
            self.assertEqual(Ad.objects.count(), 1)
            logging.info("Проверка количества записей пройдена.")

            # Проверяем, что данные сохранились корректно
            saved_ad = Ad.objects.first()
            self.assertEqual(saved_ad.title, "Продам ноутбук")
            self.assertEqual(saved_ad.description, "Отличное состояние, 16GB RAM")
            logging.info("Проверка полей title и description пройдена.")

            # По умолчанию объявление должно быть не одобрено (is_approved=False)
            self.assertFalse(saved_ad.is_approved)
            logging.info("Проверка поля is_approved пройдена.")

        except AssertionError as e:
            # Если тест упал — записываем ошибку в лог
            logging.error(f"Тест провален! Ошибка: {e}")
            raise  # Пробрасываем ошибку дальше, чтобы Django её увидел и покрасил в красный цвет
        except Exception as e:
            logging.error(f"Произошла непредвиденная ошибка: {e}")
            raise
        else:
            logging.info("Тест успешно завершен!")