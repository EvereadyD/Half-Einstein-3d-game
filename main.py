import math
import arcade
import arcade.gui

SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
FOV = math.pi / 3          # Field Of View
NUM_RAYS = 160             # Количество лучей (влияет на детализацию и FPS)
MOVE_SPEED = 3.0           # Скорость ходьбы (клеток в секунду)
ROT_SPEED = 2.5            # Скорость поворота (радиан в секунду)

class MainMenu(arcade.View):
    def __init__(self):
        super().__init__()
        self.manager = arcade.gui.UIManager()
        # arcade.load_sound("03. E1M1 - At Doom's Gate.mp3", streaming=True).play(loop=True, volume=0.5)


        layout = arcade.gui.UIBoxLayout(space_between=16)

        # title = arcade.gui.UILabel("Half-Einstein", bold=True, font_size=30, font_name="arial")
        logo_texture = arcade.load_texture("Scan2026-12-19_193857_page-0001.png")
        title = arcade.gui.UIImage(texture=logo_texture, width=600, height=450)

        new_game_btn = arcade.gui.UIFlatButton(text="New Game", bold=True, font_size=16, font_name="trebuchet")
        load_game_btn = arcade.gui.UIFlatButton(text="Load Game", bold=True, font_size=16, font_name="trebuchet")
        difficulty_btn = arcade.gui.UIFlatButton(text="Difficulty", bold=True, font_size=16, font_name="trebuchet")
        settings_btn = arcade.gui.UIFlatButton(text="Settings", bold=True, font_size=16, font_name="trebuchet")
        key_setup_btn = arcade.gui.UIFlatButton(text="Key Setup", bold=True, font_size=16, font_name="trebuchet")
        exit_game_btn = arcade.gui.UIFlatButton(text="Exit Game", bold=True, font_size=16, font_name="trebuchet")

        new_game_btn.on_click = self.on_new_game
        exit_game_btn.on_click = self.on_exit_game

        self.player = None

        layout.add(title)
        layout.add(new_game_btn)
        layout.add(load_game_btn)
        layout.add(difficulty_btn)
        layout.add(settings_btn)
        layout.add(key_setup_btn)
        layout.add(exit_game_btn)

        anchor = arcade.gui.UIAnchorLayout()
        anchor.add(child=layout, anchor_x="center_x", anchor_y="center_y")
        self.manager.add(anchor)

    def on_show_view(self):
        arcade.set_background_color(arcade.color.DARK_RED)
        self.window.set_mouse_visible(True)
        if self.player == None:
            self.player = arcade.load_sound("03. E1M1 - At Doom's Gate.mp3", streaming=True).play(loop=True, volume=0.5)
        self.manager.enable()

    def on_hide_view(self):
        arcade.stop_sound(self.player)
        self.manager.disable()

    def on_new_game(self, event):
        arcade.load_sound("half-life-button.mp3").play(volume=0.5)
        game_view = MyGame()
        self.window.show_view(game_view)

    def on_exit_game(self, event):
        arcade.load_sound("half-life-button.mp3").play(volume=0.5)
        arcade.exit()

    def on_draw(self):
        self.clear()
        self.manager.draw()

class LoadGameMenu(arcade.View):
    ...

class DifficultyMenu(arcade.View):
    ...

class SettingsMenu(arcade.View):
    ...

class KeySetupMenu(arcade.View):
    ...

class MyGame(arcade.View):
    def __init__(self):
        super().__init__()
        self.map = []
        for lines in open("level1_map.txt"):
            lines = lines.replace("[", "").replace("]", "").replace(",", " ")
            self.map.append([int(x) for x in lines.split()])

        self.x = 1.5
        self.y = 1.5
        self.angle = 0.0

        # Состояние зажатых клавиш
        self.keys_pressed = set()

    def on_show_view(self):
        self.window.set_mouse_visible(False)

    def cast_ray(self, ray_angle):
        x = self.x #достаем координату х
        y = self.y #достаем координату y
        dx = math.cos(ray_angle) #проекция
        dy = math.sin(ray_angle) #проекция

        i = 0
        while self.map[math.floor(y)][math.floor(x)] == 0: #определяем на карте 0 или 1: y, x тк это поле и столбец
            x += dx * 0.01
            y += dy * 0.01
            i += 1
            if i > 2000:
                break

        distance = math.sqrt((x - self.x) ** 2 + (y - self.y) ** 2)
        distance *= math.cos(ray_angle - self.angle)
        return distance

    def on_draw(self):
        self.clear()

        # Рисуем потолок и пол
        arcade.draw_lrbt_rectangle_filled(0, SCREEN_WIDTH, SCREEN_HEIGHT / 2, SCREEN_HEIGHT, arcade.color.DARK_SLATE_GRAY)
        arcade.draw_lrbt_rectangle_filled(0, SCREEN_WIDTH, 0, SCREEN_HEIGHT / 2, arcade.color.DIM_GRAY)

        slice_width = SCREEN_WIDTH / NUM_RAYS
        start_angle = self.angle - FOV / 2

        wall_sheet = arcade.load_spritesheet("wall_desert_1.png")
        tex_width, tex_height = wall_sheet.image.size

        wall_slices = [
            wall_sheet.get_texture(arcade.LBWH(x, 0, 1, tex_height))
            for x in range(tex_width)
        ]

        for ray in range(NUM_RAYS):
            ray_angle = start_angle + (ray / NUM_RAYS) * FOV
            distance = self.cast_ray(ray_angle)

            wall_height = min(SCREEN_HEIGHT, 400 / distance) if distance > 0 else SCREEN_HEIGHT

            left = ray * slice_width
            bottom = (SCREEN_HEIGHT - wall_height) / 2

            # Вычисляем нужную полоску текстуры (аналог вашего кода на C++)
            tex_x = int(ray * slice_width) % tex_width

            # Рисуем полоску текстуры вместо желтого прямоугольника
            arcade.draw_texture_rect(
                wall_slices[tex_x],
                arcade.LBWH(left, bottom, slice_width, wall_height),
                pixelated=True  # Чтобы пиксели не размывались при растяжении
            )

            # # Затемнение стен в зависимости от дальности (эффект тумана)
            # # color = (shade, shade // 2, shade // 3)
            # color = arcade.color.ARCADE_YELLOW
            #
            # left = ray * slice_width
            # right = left + slice_width
            # bottom = (SCREEN_HEIGHT - wall_height) / 2
            # top = bottom + wall_height
            #
            # arcade.draw_lrbt_rectangle_filled(left, right, bottom, top, color)


    def on_update(self, delta_time: float):
        # Поворот влево/вправо
        if arcade.key.A in self.keys_pressed:
            self.angle -= ROT_SPEED * delta_time
        if arcade.key.D in self.keys_pressed:
            self.angle += ROT_SPEED * delta_time

        # Движение вперед/назад с проверкой стен
        move_step = 0.0
        if arcade.key.W in self.keys_pressed:
            move_step = MOVE_SPEED * delta_time
        if arcade.key.S in self.keys_pressed:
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
        print(self.keys_pressed)
        if key == arcade.key.ESCAPE:
            self.window.show_view(MainMenu())


    def on_key_release(self, key, modifiers):
        self.keys_pressed.discard(key)



def main():
    window = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, "Half-Einstein", resizable=True)
    window.show_view(MainMenu())
    arcade.run()


if __name__ == "__main__":
    main()
