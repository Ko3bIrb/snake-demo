"""Игра «Изгиб Питона» с управлением стрелками клавиатуры."""

from random import choice

import pygame

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
CELL_SIZE = (GRID_SIZE, GRID_SIZE)
CENTER = (GRID_WIDTH // 2 * GRID_SIZE, GRID_HEIGHT // 2 * GRID_SIZE)
CELLS = frozenset(
    (x * GRID_SIZE, y * GRID_SIZE)
    for x in range(GRID_WIDTH)
    for y in range(GRID_HEIGHT)
)

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
# Из текущего направления разрешён поворот только на 90 градусов.
TURNS = {
    (pygame.K_UP, LEFT): UP,
    (pygame.K_UP, RIGHT): UP,
    (pygame.K_DOWN, LEFT): DOWN,
    (pygame.K_DOWN, RIGHT): DOWN,
    (pygame.K_LEFT, UP): LEFT,
    (pygame.K_LEFT, DOWN): LEFT,
    (pygame.K_RIGHT, UP): RIGHT,
    (pygame.K_RIGHT, DOWN): RIGHT,
}

BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
SPEED = 20
TITLE = 'Изгиб Питона'

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption(TITLE)
clock = pygame.time.Clock()


class GameObject:
    """Объект на клетчатом игровом поле."""

    def __init__(self, body_color=None):
        """Задаёт цвет и начальную позицию объекта."""
        self.position = CENTER
        self.body_color = body_color

    def draw_cell(self, position):
        """Рисует одну клетку с контуром."""
        rect = pygame.Rect(position, CELL_SIZE)
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

    def draw(self):
        """Задаёт интерфейс отрисовки для дочерних классов."""
        pass


class Apple(GameObject):
    """Яблоко, которое появляется на свободной клетке поля."""

    def __init__(self, occupied=(CENTER,)):
        """Выбирает начальное положение яблока."""
        super().__init__(APPLE_COLOR)
        self.randomize_position(occupied)

    def randomize_position(self, occupied=(CENTER,)):
        """Выбирает случайную клетку вне тела змейки."""
        self.position = choice(tuple(CELLS.difference(occupied)))

    def draw(self):
        """Отрисовывает яблоко."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """Змейка, сегменты которой перечислены от головы к хвосту."""

    def __init__(self):
        """Создаёт змейку в центре игрового поля."""
        super().__init__(SNAKE_COLOR)
        self.reset()

    def reset(self):
        """Возвращает змейку к начальной длине, позиции и направлению."""
        self.position = CENTER
        self.positions = [self.position]
        self.length = 1
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def get_head_position(self):
        """Возвращает координаты головы."""
        return self.positions[0]

    def update_direction(self):
        """Применяет поворот перед очередным шагом."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Сдвигает змейку на клетку с переходом через границы поля."""
        x, y = self.get_head_position()
        dx, dy = self.direction
        self.position = (
            (x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, self.position)
        self.last = None
        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def grow(self):
        """Сохраняет хвост на месте в том же кадре, когда съедено яблоко."""
        self.length += 1
        if self.last is not None:
            self.positions.append(self.last)
            self.last = None

    def hits_itself(self):
        """Проверяет самоукус. На замкнутый путь нужно хотя бы четыре шага."""
        return self.get_head_position() in self.positions[4:]

    def draw(self):
        """Обновляет только покинутую клетку хвоста и новую голову."""
        if self.last is not None:
            tail = pygame.Rect(self.last, CELL_SIZE)
            screen.fill(BOARD_BACKGROUND_COLOR, tail)
        self.draw_cell(self.get_head_position())


def handle_keys(game_object):
    """Обрабатывает закрытие окна и повороты без разворота назад."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            game_object.next_direction = TURNS.get(
                (event.key, game_object.direction), game_object.next_direction
            )


def update_caption(length, record):
    """Показывает длину змейки и лучший результат за время игры."""
    pygame.display.set_caption(
        f'{TITLE} | Длина: {length} | Рекорд: {record} | Esc — выход'
    )


def main():
    """Запускает игру и обновляет поле с заданной частотой."""
    pygame.init()
    snake = Snake()
    apple = Apple(snake.positions)
    record = snake.length
    update_caption(snake.length, record)
    screen.fill(BOARD_BACKGROUND_COLOR)
    snake.draw()
    apple.draw()
    pygame.display.flip()

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        ate_apple = snake.get_head_position() == apple.position
        if ate_apple:
            snake.grow()
            record = max(record, snake.length)

        # На заполненном поле для следующего яблока уже нет места.
        restart = snake.hits_itself() or snake.length == len(CELLS)
        if restart:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)
        if ate_apple or restart:
            apple.randomize_position(snake.positions)
            update_caption(snake.length, record)

        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
