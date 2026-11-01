import sys
from pathlib import Path
from random import randint

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Центр игрового поля:
SCREEN_CENTER = (
    (GRID_WIDTH // 2) * GRID_SIZE,
    (GRID_HEIGHT // 2) * GRID_SIZE,
)

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR = (93, 216, 228)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR = (0, 255, 0)

# Цвет «неправильной» еды (гнилое яблоко)
BAD_FOOD_COLOR = (139, 69, 19)

# Цвет камня и количество камней на поле
STONE_COLOR = (128, 128, 128)
STONES_COUNT = 5

# Цвет и размер текста счёта
SCORE_COLOR = (255, 255, 255)
SCORE_FONT_SIZE = 16

# Пиксельный шрифт в стиле аркадных автоматов:
SCORE_FONT_PATH = (
    Path(__file__).resolve().parent / 'fonts' / 'PressStart2P-Regular.ttf'
)

# Скорость движения змейки (кадров в секунду, 1 кадр = 1 клетка):
SPEED = 15

# Соответствие клавиш направлениям движения:
KEY_DIRECTIONS = {
    pygame.K_UP: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_RIGHT: RIGHT,
}

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс для всех игровых объектов."""

    def __init__(self, body_color=None, position=SCREEN_CENTER):
        self.position = position
        self.body_color = body_color

    def draw_cell(self, position, color=None):
        """Отрисовывает одну ячейку поля в заданной позиции."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, color or self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

    @staticmethod
    def erase_cell(position):
        """Затирает одну ячейку поля цветом фона."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, rect)

    def draw(self):
        """Отрисовывает объект. Переопределяется в дочерних классах."""
        raise NotImplementedError(
            f'Метод draw не определён в классе {type(self).__name__}.'
        )


class Apple(GameObject):
    """Яблоко, которое появляется в случайной клетке поля."""

    def __init__(self, body_color=APPLE_COLOR, occupied_positions=()):
        super().__init__(body_color)
        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions=()):
        """Перемещает объект в случайную свободную клетку поля."""
        while True:
            self.position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if self.position not in occupied_positions:
                break

    def draw(self):
        """Отрисовывает яблоко на экране."""
        self.draw_cell(self.position)


class BadFood(Apple):
    """«Неправильная» еда, которая укорачивает змейку."""

    def __init__(self, body_color=BAD_FOOD_COLOR, occupied_positions=()):
        super().__init__(
            body_color=body_color, occupied_positions=occupied_positions
        )


class Stone(Apple):
    """Камень размером в одну клетку. Столкновение с ним сбрасывает змейку."""

    def __init__(self, body_color=STONE_COLOR, occupied_positions=()):
        super().__init__(
            body_color=body_color, occupied_positions=occupied_positions
        )


class Snake(GameObject):
    """Змейка."""

    def __init__(self, body_color=SNAKE_COLOR):
        super().__init__(body_color)
        self.reset()

    def reset(self):
        """Возвращает змейку в начальное состояние и очищает поле."""
        screen.fill(BOARD_BACKGROUND_COLOR)
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def update_direction(self):
        """Применяет направление, выбранное игроком."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def shrink(self):
        """Укорачивает змейку на один сегмент (если длина больше 1)."""
        if self.length <= 1:
            return
        self.length -= 1
        # Хвост, срезанный в move(), уже хранится в self.last,
        # поэтому этот сегмент затираем сразу.
        self.erase_cell(self.positions.pop())

    def get_head_position(self):
        """Возвращает позицию головы змейки."""
        return self.positions[0]

    def move(self):
        """Сдвигает змейку на одну клетку в текущем направлении.

        При выходе за край поля змейка появляется с противоположной стороны.
        """
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        new_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)
        self.last = (
            self.positions.pop() if len(self.positions) > self.length else None
        )

    def draw(self):
        """Отрисовывает голову змейки и затирает её последний сегмент."""
        self.draw_cell(self.get_head_position())

        if self.last:
            self.erase_cell(self.last)


def handle_keys(game_object):
    """Обрабатывает нажатия клавиш и закрытие окна."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type != pygame.KEYDOWN:
            continue
        if event.key == pygame.K_ESCAPE:
            pygame.quit()
            sys.exit()
        new_direction = KEY_DIRECTIONS.get(event.key)
        if new_direction is None:
            continue
        # Запрещаем разворот на 180 градусов.
        opposite = (-game_object.direction[0], -game_object.direction[1])
        if new_direction != opposite:
            game_object.next_direction = new_direction


def load_score_font():
    """Загружает аркадный шрифт, а если его нет — стандартный."""
    if SCORE_FONT_PATH.exists():
        return pygame.font.Font(SCORE_FONT_PATH, SCORE_FONT_SIZE)
    return pygame.font.Font(None, SCORE_FONT_SIZE * 2)


def draw_score(font, score):
    """Выводит текущий счёт в левом верхнем углу экрана."""
    # Без сглаживания, чтобы пиксели шрифта оставались чёткими.
    # Фон текста и запас пробелов затирают предыдущее значение счёта,
    # так как экран целиком больше не очищается каждый кадр.
    text = font.render(
        f'SCORE: {score:<4}', False, SCORE_COLOR, BOARD_BACKGROUND_COLOR
    )
    screen.blit(text, (10, 10))


def get_occupied_positions(snake, *game_objects):
    """Возвращает множество клеток, занятых змейкой и объектами."""
    occupied = set(snake.positions)
    occupied.update(game_object.position for game_object in game_objects)
    return occupied


def place_stones(snake, stones):
    """Раскладывает камни, не задевая змейку и строку, где она стартует.

    Стартовая строка остаётся свободной, чтобы змейка не врезалась
    в камень сразу после начала игры или сброса.
    """
    start_row = {
        (x * GRID_SIZE, SCREEN_CENTER[1]) for x in range(GRID_WIDTH)
    }
    placed = []
    for stone in stones:
        occupied = get_occupied_positions(snake, *placed) | start_row
        stone.randomize_position(occupied)
        placed.append(stone)


def create_stones(snake):
    """Создаёт STONES_COUNT камней и раскладывает их по полю."""
    stones = [Stone() for _ in range(STONES_COUNT)]
    place_stones(snake, stones)
    return stones


def relocate_food(snake, foods, apple, bad_food, stones):
    """Переносит указанную еду в свободные клетки поля."""
    for food in foods:
        food.randomize_position(
            get_occupied_positions(snake, apple, bad_food, *stones)
        )


def restart_round(snake, apple, bad_food, stones):
    """Сбрасывает змейку и заново раскладывает камни и еду."""
    snake.reset()
    place_stones(snake, stones)
    relocate_food(snake, (apple, bad_food), apple, bad_food, stones)


def handle_collisions(snake, apple, bad_food, stones):
    """Проверяет, во что врезалась или что съела голова змейки."""
    head = snake.get_head_position()
    stone_positions = {stone.position for stone in stones}

    if head in stone_positions or head in snake.positions[1:]:
        restart_round(snake, apple, bad_food, stones)
    elif head == apple.position:
        snake.length += 1
        relocate_food(snake, (apple,), apple, bad_food, stones)
    elif head == bad_food.position and snake.length > 1:
        snake.shrink()
        relocate_food(snake, (bad_food,), apple, bad_food, stones)
    elif head == bad_food.position:
        # Укорачивать некуда — это проигрыш.
        restart_round(snake, apple, bad_food, stones)


def main():
    """Запускает основной игровой цикл."""
    # Инициализация PyGame:
    pygame.init()
    font = load_score_font()
    snake = Snake()
    stones = create_stones(snake)
    apple = Apple(
        occupied_positions=get_occupied_positions(snake, *stones)
    )
    bad_food = BadFood(
        occupied_positions=get_occupied_positions(snake, apple, *stones)
    )

    while True:
        clock.tick(SPEED)

        # Обработка событий и обновление состояния:
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        # Проверка столкновений:
        handle_collisions(snake, apple, bad_food, stones)

        # Отрисовка (весь экран очищается только в Snake.reset):
        for stone in stones:
            stone.draw()
        apple.draw()
        bad_food.draw()
        snake.draw()
        draw_score(font, snake.length - 1)
        pygame.display.update()


if __name__ == '__main__':
    main()
