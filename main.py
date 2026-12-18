import math
import arcade

SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
FOV = math.pi / 3          # Угол обзора (60 градусов)
NUM_RAYS = 160             # Количество лучей (влияет на детализацию и FPS)
MOVE_SPEED = 3.0           # Скорость ходьбы (клеток в секунду)
ROT_SPEED = 2.5            # Скорость поворота (радиан в секунду)


class MyGame(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, "Half-Einstein")
        self.map = [
                        [1, 1, 1, 1, 1, 1, 1, 1, 1],
                        [1, 0, 0, 0, 0, 0, 0, 0, 1],
                        [1, 0, 1, 0, 1, 0, 1, 1, 1],
                        [1, 0, 0, 0, 0, 0, 0, 0, 1],
                        [1, 0, 1, 1, 0, 1, 0, 0, 1],
                        [1, 0, 1, 0, 0, 1, 0, 0, 1],
                        [1, 0, 1, 1, 0, 1, 1, 1, 1],
                        [1, 0, 0, 0, 0, 0, 0, 0, 1],
                        [1, 0, 1, 0, 0, 0, 0, 0, 1],
                        [1, 1, 1, 1, 1, 1, 1, 1, 1]
                    ]

        # Центр клетки (4, 4) и направление взгляда (в радианах)
        self.x = 4.5
        self.y = 4.5
        self.angle = 0.0

        # Состояние зажатых клавиш
        self.keys_pressed = set()

    def cast_ray(self, ray_angle: float) -> float:
        x = self.x
        y = self.y
        dx = math.cos(ray_angle)
        dy = math.sin(ray_angle)

        i = 0
        while self.map[math.floor(y)][math.floor(x)] == 0:
            x += dx * 0.02
            y += dy * 0.02
            i += 1
            if i > 2000:
                break

        distance = math.hypot(x - self.x, y - self.y)
        distance *= math.cos(ray_angle - self.angle)
        return distance

    def on_draw(self):
        self.clear()

        # Рисуем потолок и пол
        arcade.draw_lrbt_rectangle_filled(0, SCREEN_WIDTH, SCREEN_HEIGHT / 2, SCREEN_HEIGHT, arcade.color.DARK_SLATE_GRAY)
        arcade.draw_lrbt_rectangle_filled(0, SCREEN_WIDTH, 0, SCREEN_HEIGHT / 2, arcade.color.DIM_GRAY)

        slice_width = SCREEN_WIDTH / NUM_RAYS
        start_angle = self.angle - FOV / 2

        for ray in range(NUM_RAYS):
            ray_angle = start_angle + (ray / NUM_RAYS) * FOV
            distance = self.cast_ray(ray_angle)

            wall_height = min(SCREEN_HEIGHT, 400 / distance) if distance > 0 else SCREEN_HEIGHT

            # Затемнение стен в зависимости от дальности (эффект тумана)
            # color = (shade, shade // 2, shade // 3)
            color = arcade.color.ARCADE_YELLOW

            left = ray * slice_width
            right = left + slice_width
            bottom = (SCREEN_HEIGHT - wall_height) / 2
            top = bottom + wall_height

            arcade.draw_lrbt_rectangle_filled(left, right, bottom, top, color)

    def on_update(self, delta_time: float):
        # Поворот влево/вправо
        if arcade.key.LEFT in self.keys_pressed:
            self.angle -= ROT_SPEED * delta_time
        if arcade.key.RIGHT in self.keys_pressed:
            self.angle += ROT_SPEED * delta_time

        # Движение вперед/назад с проверкой стен
        move_step = 0.0
        if arcade.key.UP in self.keys_pressed:
            move_step = MOVE_SPEED * delta_time
        if arcade.key.DOWN in self.keys_pressed:
            move_step = -MOVE_SPEED * delta_time

        if move_step != 0.0:
            next_x = self.x + math.cos(self.angle) * move_step
            next_y = self.y + math.sin(self.angle) * move_step

            # Двигаем по осям раздельно, чтобы игрок скользил вдоль стен
            if self.map[math.floor(self.y)][math.floor(next_x)] == 0:
                self.x = next_x
            if self.map[math.floor(next_y)][math.floor(self.x)] == 0:
                self.y = next_y

    def on_key_press(self, key, modifiers):
        self.keys_pressed.add(key)

    def on_key_release(self, key, modifiers):
        self.keys_pressed.discard(key)


def main():
    game = MyGame()
    arcade.run()


if __name__ == "__main__":
    main()
