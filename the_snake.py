from random import choice

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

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

# Скорость движения змейки:
SPEED = 20

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()


START_POSITION = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
DIRECTIONS = {
    pygame.K_UP: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_RIGHT: RIGHT,
}


class GameObject:
    """Базовый объект на игровом поле."""

    def __init__(self, position=None, body_color=None):
        """Сохранить координаты и цвет."""
        self.position = START_POSITION if position is None else position
        self.body_color = body_color

    def draw(self):
        """Потребовать от подкласса реализовать отрисовку."""
        raise NotImplementedError


class Apple(GameObject):
    """Яблоко, которое появляется на свободной ячейке."""

    def __init__(self, occupied=()):
        """Создать яблоко и выбрать его начальную позицию."""
        super().__init__(body_color=APPLE_COLOR)
        self.randomize_position(occupied)

    def draw(self):
        """Нарисовать яблоко в текущей позиции."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

    def randomize_position(self, occupied=()):
        """Выбрать случайную координату среди свободных ячеек."""
        occupied = set(occupied)
        free_cells = [
            (x * GRID_SIZE, y * GRID_SIZE)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x * GRID_SIZE, y * GRID_SIZE) not in occupied
        ]
        self.position = choice(free_cells)


class Snake(GameObject):
    """Змейка с головой в начале списка сегментов."""

    def __init__(self):
        """Поставить голову в центр поля и задать начальное направление."""
        super().__init__(body_color=SNAKE_COLOR)
        self.reset()

    def update_direction(self):
        """Применить поворот, запрошенный при обработке клавиш."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Переместить голову на одну клетку и сохранить ушедший хвост."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        self.position = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, self.position)
        self.last = None
        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def grow(self):
        """Вернуть хвостовой сегмент после съедания яблока."""
        self.positions.append(self.last)
        self.length = len(self.positions)
        self.last = None

    def draw(self):
        """Нарисовать все сегменты змейки."""
        for position in self.positions:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

    def get_head_position(self):
        """Вернуть координаты головы."""
        return self.positions[0]

    def reset(self):
        """Вернуть змейку в центр поля с длиной в одну ячейку."""
        self.position = START_POSITION
        self.positions = [self.position]
        self.length = 1
        self.direction = RIGHT
        self.next_direction = None
        self.last = None


def handle_keys(game_object):
    """Обработать выход из игры и повороты без разворота на 180 градусов."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            new_direction = DIRECTIONS.get(event.key)
            dx, dy = game_object.direction
            if new_direction is not None and new_direction != (-dx, -dy):
                game_object.next_direction = new_direction


def main():
    """Запустить игру и обновлять поле после каждого хода."""
    pygame.init()
    snake = Snake()
    apple = Apple(snake.positions)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        head = snake.get_head_position()
        if head in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)
        elif head == apple.position:
            snake.grow()
            if snake.length == GRID_WIDTH * GRID_HEIGHT:
                snake.reset()
            apple.randomize_position(snake.positions)

        screen.fill(BOARD_BACKGROUND_COLOR)
        apple.draw()
        snake.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
