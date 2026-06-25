import asyncio
from itertools import islice

import flet as ft

ft.context.disable_auto_update()


class IconBrowser(ft.Container):
    def __init__(self, icon_set, expand=False, height=500, key_prefix=None):
        super().__init__()
        self.icon_set = icon_set
        self.key_prefix = key_prefix
        self.padding = ft.Padding(left=16, right=16, top=12, bottom=12)
        if expand:
            self.expand = expand
        else:
            self.height = height

    def build(self):
        def batches(iterable, batch_size):
            iterator = iter(iterable)
            while batch := list(islice(iterator, batch_size)):
                yield batch

        icons_list = list(self.icon_set)
        search_icon = (
            self.icon_set.SEARCH if hasattr(self.icon_set, "SEARCH") else ft.Icons.SEARCH
        )

        async def search_click():
            await display_icons(search_txt.value)

        search_txt = ft.TextField(
            key=f"{self.key_prefix}_search_input" if self.key_prefix else None,
            expand=1,
            hint_text="キーワードを入力（* で全件表示）",
            autofocus=True,
            on_submit=search_click,
            border_radius=12,
            filled=True,
        )

        search_query = ft.Row(
            [
                search_txt,
                ft.IconButton(
                    key=f"{self.key_prefix}_search_button" if self.key_prefix else None,
                    icon=search_icon,
                    on_click=search_click,
                    icon_size=24,
                    style=ft.ButtonStyle(shape=ft.CircleBorder()),
                ),
            ]
        )

        search_results = ft.GridView(
            expand=1,
            runs_count=10,
            max_extent=150,
            spacing=8,
            run_spacing=8,
            child_aspect_ratio=1,
        )
        status_bar = ft.Text(size=12, color=ft.Colors.OUTLINE)

        async def copy_to_clipboard(e):
            icon_key = e.control.data
            await ft.Clipboard().set(icon_key)
            self.page.show_dialog(
                ft.SnackBar(
                    ft.Text(f"コピーしました: {icon_key}"),
                    show_close_icon=True,
                )
            )

        def search_icons(search_term: str):
            all_icons = 0
            for icon in icons_list:
                icon_name = icon.name
                if all_icons == 1 or search_term != "":
                    if search_term != "" and search_term in icon_name:
                        all_icons = 0
                        yield icon
                    elif search_term == "*":
                        all_icons = 1
                        search_term = ""
                        yield icon
                    elif search_term == "" and all_icons == 1:
                        yield icon
                    else:
                        all_icons = 0

        async def display_icons(search_term: str):
            search_query.disabled = True
            self.update()
            search_results.controls.clear()
            search_results.update()

            for batch in batches(search_icons(search_term.upper()), 500):
                for icon in batch:
                    icon_name = icon.name
                    icon_key = f"ft.{icon.__class__.__name__}.{icon_name}"
                    search_results.controls.append(
                        ft.TextButton(
                            content=ft.Container(
                                content=ft.Column(
                                    [
                                        ft.Icon(icon=icon.value, size=28),
                                        ft.Text(
                                            value=icon_name,
                                            size=11,
                                            width=120,
                                            no_wrap=True,
                                            text_align=ft.TextAlign.CENTER,
                                            color=ft.Colors.ON_SURFACE_VARIANT,
                                        ),
                                    ],
                                    spacing=6,
                                    alignment=ft.MainAxisAlignment.CENTER,
                                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                ),
                                alignment=ft.Alignment.CENTER,
                                border_radius=10,
                                padding=6,
                            ),
                            tooltip=f"{icon_key}\nクリックでコピー",
                            on_click=copy_to_clipboard,
                            data=icon_key,
                        )
                    )
                status_bar.value = f"{len(search_results.controls)} 件"
                self.update()
                await asyncio.sleep(0.1)

            if len(search_results.controls) == 0:
                self.page.show_dialog(ft.SnackBar(ft.Text("アイコンが見つかりませんでした")))
            search_query.disabled = False
            self.update()

        self.content = ft.Column(
            [search_query, search_results, status_bar],
            expand=True,
            spacing=10,
        )


class IconQuiz(ft.Container):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.expand = True
        self.padding = 24

    def build(self):
        import random

        icons_list = [i for i in ft.Icons if hasattr(i, "name")]
        self._score = 0
        self._total = 0
        self._correct_icon = None

        score_text = ft.Text("Score: 0 / 0", size=15, weight=ft.FontWeight.W_600)

        icon_card = ft.Container(
            content=ft.Icon(icon=ft.Icons.HELP, size=96, color=ft.Colors.PRIMARY),
            width=160,
            height=160,
            border_radius=24,
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGH,
            alignment=ft.Alignment.CENTER,
            shadow=ft.BoxShadow(blur_radius=16, color=ft.Colors.with_opacity(0.12, ft.Colors.BLACK)),
        )

        question_text = ft.Text("このアイコンの名前は？", size=16, weight=ft.FontWeight.W_500)

        result_text = ft.Text(size=15, weight=ft.FontWeight.W_600)

        choices_row = ft.Row(
            wrap=True,
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=10,
            run_spacing=10,
        )

        next_btn = ft.Button(
            content=ft.Row(
                [ft.Icon(ft.Icons.ARROW_FORWARD, size=18), ft.Text("次の問題へ")],
                spacing=6,
                tight=True,
            ),
            on_click=lambda e: next_question(),
            visible=False,
            bgcolor=ft.Colors.PRIMARY,
            color=ft.Colors.ON_PRIMARY,
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12)),
        )

        def next_question():
            result_text.value = ""
            next_btn.visible = False
            correct = random.choice(icons_list)
            self._correct_icon = correct
            wrong_pool = [i for i in icons_list if i != correct]
            options = random.sample(wrong_pool, 3) + [correct]
            random.shuffle(options)

            icon_card.content = ft.Icon(icon=correct.value, size=96, color=ft.Colors.PRIMARY)

            choices_row.controls.clear()
            for opt in options:
                choices_row.controls.append(
                    ft.Button(
                        content=ft.Text(opt.name, size=13),
                        data=opt == correct,
                        on_click=on_answer,
                        width=210,
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=10),
                        ),
                    )
                )
            self.update()

        def on_answer(e):
            self._total += 1
            is_correct = e.control.data
            if is_correct:
                self._score += 1
                result_text.value = "✅ 正解！"
                result_text.color = ft.Colors.GREEN
            else:
                result_text.value = f"❌ 不正解　正解: {self._correct_icon.name}"
                result_text.color = ft.Colors.ERROR
            score_text.value = f"Score: {self._score} / {self._total}"

            # 正解ボタンを緑、不正解ボタンを赤にハイライト
            for btn in choices_row.controls:
                btn.disabled = True
                if btn.data:
                    btn.bgcolor = ft.Colors.GREEN_100
                elif btn == e.control:
                    btn.bgcolor = ft.Colors.RED_100

            next_btn.visible = True
            self.update()

        next_question()

        self.content = ft.Column(
            [
                ft.Row([score_text], alignment=ft.MainAxisAlignment.END),
                ft.Container(
                    content=icon_card,
                    alignment=ft.Alignment.CENTER,
                    padding=ft.Padding(top=8, bottom=8, left=0, right=0),
                ),
                question_text,
                choices_row,
                result_text,
                ft.Container(content=next_btn, alignment=ft.Alignment.CENTER),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
            expand=True,
            spacing=16,
        )


def main(page: ft.Page):
    page.title = "Flet Icons Browser"
    page.theme_mode = ft.ThemeMode.SYSTEM
    page.add(
        ft.SafeArea(
            expand=True,
            content=ft.Tabs(
                selected_index=0,
                length=3,
                expand=True,
                content=ft.Column(
                    expand=True,
                    controls=[
                        ft.TabBar(
                            tabs=[
                                ft.Tab(label="Material", icon=ft.Icons.WIDGETS),
                                ft.Tab(label="Cupertino", icon=ft.Icons.APPLE),
                                ft.Tab(label="Quiz", icon=ft.Icons.QUIZ),
                            ],
                            divider_height=1,
                        ),
                        ft.TabBarView(
                            expand=True,
                            controls=[
                                IconBrowser(ft.Icons, expand=True, key_prefix="material_icons"),
                                IconBrowser(ft.CupertinoIcons, expand=True, key_prefix="cupertino_icons"),
                                IconQuiz(),
                            ],
                        ),
                    ],
                ),
            ),
        )
    )


if __name__ == "__main__":
    ft.run(main)
