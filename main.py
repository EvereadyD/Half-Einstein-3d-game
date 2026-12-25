import math
import arcade
import arcade.gui

SCREEN_WIDTH = arcade.get_display_size()[0]
SCREEN_HEIGHT = arcade.get_display_size()[1]
FOV = math.pi / 3  # 60
NUM_RAYS = 170  # Количество лучей (влияет на детализацию и FPS)
MOVE_SPEED = 3.0  # Скорость ходьбы (клеток в секунду)
ROT_SPEED = 2.5  # Скорость поворота (радиан в секунду)


class MainMenu(arcade.View):
    def __init__(self):
        super().__init__()
        self.manager = arcade.gui.UIManager()

        layout = arcade.gui.UIBoxLayout(space_between=16)

        logo_texture = arcade.load_texture("resources/Scan2026-12-19_193857_page-0001.png")
        title = arcade.gui.UIImage(texture=logo_texture, width=600, height=450)

        new_game_btn = arcade.gui.UIFlatButton(text="New Game", bold=True, font_size=16, font_name="Arial", width=200)
        load_game_btn = arcade.gui.UIFlatButton(text="Load Game", bold=True, font_size=16, font_name="Arial", width=200)
        save_game_btn = arcade.gui.UIFlatButton(text="Save Game", bold=True, font_size=16, font_name="Arial", width=200)
        difficulty_btn = arcade.gui.UIFlatButton(text="Difficulty", bold=True, font_size=16, font_name="Arial",
                                                 width=200)
        settings_btn = arcade.gui.UIFlatButton(text="Settings", bold=True, font_size=16, font_name="Arial", width=200)
        key_setup_btn = arcade.gui.UIFlatButton(text="Control", bold=True, font_size=16, font_name="Arial", width=200)
        show_map_btn = arcade.gui.UIFlatButton(text="Map Preview", bold=True, font_size=16, font_name="Arial",
                                               width=200)
        exit_game_btn = arcade.gui.UIFlatButton(text="Exit Game", bold=True, font_size=16, font_name="Arial", width=200)

        new_game_btn.on_click = self.on_new_game
        exit_game_btn.on_click = self.on_exit_game
        # show_map_btn = self.on_show_map
        difficulty_btn.on_click = self.difficulty_choice

        layout.add(title)
        layout.add(new_game_btn)
        layout.add(load_game_btn)
        layout.add(difficulty_btn)
        layout.add(settings_btn)
        layout.add(key_setup_btn)
        layout.add(show_map_btn)
        layout.add(exit_game_btn)

        anchor = arcade.gui.UIAnchorLayout()
        anchor.add(child=layout, anchor_x="center_x", anchor_y="center_y")
        self.manager.add(anchor)

    def on_show_view(self):
        arcade.set_background_color(arcade.color.DARK_RED)
        self.window.set_mouse_visible(True)
        if self.window.menu_player is None:
            self.window.menu_player = arcade.load_sound("resources/03. E1M1 - At Doom's Gate.mp3", streaming=True).play(
                loop=True, volume=0.5)

        self.manager.enable()

    def on_hide_view(self):
        self.manager.disable()

    def on_new_game(self, event):
        arcade.load_sound("resources/half-life-button.mp3").play(volume=0.5)
        if self.window.menu_player is not None:
            arcade.stop_sound(self.window.menu_player)
            self.window.menu_player = None
        game_view = MyGame()
        self.window.show_view(game_view)

    def on_exit_game(self, event):
        arcade.load_sound("resources/half-life-button.mp3").play(volume=0.5)
        arcade.exit()

    def difficulty_choice(self, event):
        arcade.load_sound("resources/half-life-button.mp3").play(volume=0.5)
        game_view = DifficultyMenu()
        self.window.show_view(game_view)

    def on_draw(self):
        self.clear()
        self.manager.draw()


class LoadGameMenu(arcade.View):
    ...


class DifficultyMenu(arcade.View):
    def __init__(self):
        super().__init__()
        self.manager = arcade.gui.UIManager()

        self.player = None

        layout = arcade.gui.UIBoxLayout(space_between=16)

        logo_texture = arcade.load_texture("resources/Scan2026-12-19_193857_page-0001.png")
        title = arcade.gui.UIImage(texture=logo_texture, width=600, height=450)

        options_list = ["Let me play, mommy", "Gonna get hot soon!", "I am the danger incarnate"]
        dropdown_lst = arcade.gui.UIDropdown(options=options_list, default=options_list[0], width=200)
        back_to_main_menu_btn = arcade.gui.UIFlatButton(text="Back to main menu", bold=True, font_size=16,
                                                        font_name="trebuchet", width=200)
        # dropdown_lst.on_change = lambda value: value
        # if dropdown_lst.on_change == options_list[0]:
        #     arcade.load_sound("resources/half-life-button.mp3").play(volume=0.5)

        back_to_main_menu_btn.on_click = self.back_to_main_menu

        layout.add(title)
        layout.add(dropdown_lst)
        layout.add(back_to_main_menu_btn)

        anchor = arcade.gui.UIAnchorLayout()
        anchor.add(child=layout, anchor_x="center_x", anchor_y="center_y")
        self.manager.add(anchor)

    def on_show_view(self):
        arcade.set_background_color(arcade.color.DARK_RED)
        self.window.set_mouse_visible(True)
        self.manager.enable()

    def on_hide_view(self):
        self.manager.disable()

    def back_to_main_menu(self, event):
        arcade.load_sound("resources/half-life-button.mp3").play(volume=0.5)
        self.manager.disable()
        game_view = MainMenu()
        self.window.show_view(game_view)

    def on_draw(self):
        self.clear()
        self.manager.draw()


class SettingsMenu(arcade.View):
    ...


class KeySetupMenu(arcade.View):
    ...


class MyGame(arcade.View):
    def __init__(self):
        super().__init__()
        self.map = []
        for lines in open("resources/level4_map.txt"):
            lines = lines.replace("[", "").replace("]", "").replace(",", " ")
            self.map.append([int(x) for x in lines.split()])

        wall_sheet = arcade.load_spritesheet("resources/Brick_0.png")
        tex_width, tex_height = wall_sheet.image.size

        self.wall_slices = [
            wall_sheet.get_texture(arcade.LBWH(x, 0, 32, tex_height))
            for x in range(0, tex_width, 32)
        ]

        self.gun_tex_0 = arcade.load_texture("resources/full2.jpeg")
        self.gun_tex_1 = arcade.load_texture("resources/full3.jpeg")

        # задали точку спавна:
        self.x = 1.5
        self.y = 1.5
        self.angle = 0.0

        self.player_steps1 = arcade.load_sound("resources/npc_step1.wav")
        self.player_steps2 = arcade.load_sound("resources/npc_step2.wav")
        self.step1_timer = 0.4

        # Состояние зажатых клавиш
        self.keys_pressed = set()

    def on_show_view(self):
        self.window.set_mouse_visible(False)
        if self.window.game_player is None:
            self.window.game_player = arcade.load_sound(
                "resources/Robert Prince - Get Them Before They Get You (hitmo.net).mp3",
                streaming=True).play(loop=True, volume=0.5)

    def cast_ray(self, ray_angle):
        # Это динамические координаты!!!
        x = self.x  # достаем координату х
        y = self.y  # достаем координату y
        dx = math.cos(ray_angle)  # проекция
        dy = math.sin(ray_angle)  # проекция

        # находим координаты 2 точки гипотенузы
        i = 0
        while self.map[math.floor(y)][math.floor(x)] == 0:  # определяем на карте 0 или 1: y, x тк это поле и столбец
            x += dx * 0.01
            y += dy * 0.01
            i += 1
            if i > 2000:
                break

        distance = math.dist([x, y], [self.x, self.y])
        distance *= math.cos(ray_angle - self.angle)
        return distance

    def on_draw(self):
        self.clear()

        # Рисуем потолок и пол
        arcade.draw_lrbt_rectangle_filled(0, SCREEN_WIDTH, SCREEN_HEIGHT / 2, SCREEN_HEIGHT,
                                          arcade.color.LIGHT_SLATE_GRAY)
        arcade.draw_lrbt_rectangle_filled(0, SCREEN_WIDTH, 0, SCREEN_HEIGHT / 2, arcade.color.DIM_GRAY)

        slice_width = SCREEN_WIDTH / NUM_RAYS
        start_angle = self.angle - FOV / 2

        for ray in range(NUM_RAYS):
            ray_angle = start_angle + (ray / NUM_RAYS) * FOV
            distance = self.cast_ray(ray_angle)

            wall_height = min(SCREEN_HEIGHT, int(277 / distance)) if distance > 0 else SCREEN_HEIGHT

            left = ray * slice_width
            bottom = (SCREEN_HEIGHT - wall_height) / 2

            # индекс для списка наших полосок
            tex_x = int(left) % len(self.wall_slices)

            arcade.draw_texture_rect(
                self.wall_slices[tex_x],
                arcade.LBWH(left, bottom, slice_width, wall_height),
                pixelated=True
            )

        arcade.draw_texture_rect(
            self.gun_tex_0,
            arcade.LBWH(SCREEN_WIDTH / 2 - 64, 0, 128, 128),
            pixelated=True
        )

    def on_update(self, delta_time: float):
        # Поворот влево/вправо
        if arcade.key.A in self.keys_pressed:
            self.angle -= ROT_SPEED * delta_time
        if arcade.key.D in self.keys_pressed:
            self.angle += ROT_SPEED * delta_time

        move_step = 0.0
        if arcade.key.W in self.keys_pressed:
            move_step = MOVE_SPEED * delta_time
        if arcade.key.S in self.keys_pressed:
            move_step = -MOVE_SPEED * delta_time

        self.step1_timer += delta_time
        if self.step1_timer >= 0.4 and arcade.key.W in self.keys_pressed:
            self.player_steps1.play(volume=0.5)
            self.step1_timer = 0.0
        if self.step1_timer >= 0.4 and arcade.key.S in self.keys_pressed:
            self.player_steps2.play(volume=0.5)
            self.step1_timer = 0.0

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
            if self.window.game_player is not None:
                arcade.stop_sound(self.window.game_player)
                self.window.game_player = None
            self.window.show_view(MainMenu())

    def on_key_release(self, key, modifiers):
        self.keys_pressed.discard(key)


def main():
    window = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, "Half-Einstein", resizable=True)
    window.menu_player = None
    window.game_player = None
    window.show_view(MainMenu())
    arcade.run()


if __name__ == "__main__":
    main()
