__version__ = "1.0"

import random
import os
import tempfile
import time
import uuid

from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.utils import platform

from kanji_data import KANJI_LIST, GROUPS, GROUP_NAMES


# ----------------------------------------
# 日本語フォント
# ----------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(BASE_DIR, "NotoSansJP-Regular.otf")

LabelBase.register(
    name="JP",
    fn_regular=FONT_PATH
)


class JPSpinnerOption(SpinnerOption):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.font_name = "JP"
        self.font_size = sp(18)


# ----------------------------------------
# 読み上げ
# ----------------------------------------

if platform == "android":

    from jnius import autoclass

    Locale = autoclass("java.util.Locale")
    PythonActivity = autoclass("org.kivy.android.PythonActivity")
    TextToSpeech = autoclass("android.speech.tts.TextToSpeech")


    class Speaker:

        def __init__(self):
            self.tts = TextToSpeech(
                PythonActivity.mActivity,
                None
            )

            # Android TTSの初期化を少し待つ
            Clock.schedule_once(self._init_tts, 1.0)

        def _init_tts(self, dt):
            self.tts.setLanguage(Locale.JAPAN)

        def speak(self, text):
            result = self.tts.speak(
                text,
                TextToSpeech.QUEUE_FLUSH,
                None
            )

            # 初期化直後などで失敗した場合は再試行
            if result == -1:
                Clock.schedule_once(
                    lambda dt: self.tts.speak(
                        text,
                        TextToSpeech.QUEUE_FLUSH,
                        None
                    ),
                    0.3
                )

        def close(self):
            self.tts.stop()
            self.tts.shutdown()


else:

    # Windowsでは現在と同じgTTS + pygame
    from gtts import gTTS
    import pygame

    pygame.mixer.init()


    class Speaker:

        def speak(self, text):

            temp_file = os.path.join(
                tempfile.gettempdir(),
                f"kanji_voice_{uuid.uuid4().hex}.mp3"
            )

            try:
                pygame.mixer.music.stop()

                tts = gTTS(
                    text=text,
                    lang="ja"
                )

                tts.save(temp_file)

                pygame.mixer.music.load(temp_file)
                pygame.mixer.music.play()

                while pygame.mixer.music.get_busy():
                    time.sleep(0.05)

                pygame.mixer.music.unload()

            finally:

                if os.path.exists(temp_file):
                    try:
                        os.remove(temp_file)
                    except OSError:
                        pass

        def close(self):

            try:
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()
            except Exception:
                pass

            pygame.mixer.quit()


# ----------------------------------------
# メイン画面
# ----------------------------------------

class KanjiLayout(BoxLayout):

    def __init__(self, **kwargs):

        super().__init__(
            orientation="vertical",
            padding=dp(20),
            spacing=dp(10),
            **kwargs
        )

        self.speaker = Speaker()

        self.current_group = "All（全193問）"
        self.current_indexes = GROUPS[self.current_group]

        self.current_index = random.choice(
            self.current_indexes
        )

        self.current_word = KANJI_LIST[
            self.current_index
        ][0]

        self.current_yomi = KANJI_LIST[
            self.current_index
        ][1]


        # タイトル
        self.add_widget(
            Label(
                text="小学5年生用漢字アプリ Ver3",
                font_name="JP",
                font_size=sp(24),
                size_hint_y=0.12
            )
        )


        # グループ選択
        self.spinner = Spinner(
            text=self.current_group,
            values=GROUP_NAMES,
            option_cls=JPSpinnerOption,
            font_name="JP",
            font_size=sp(17),
            size_hint_y=0.10
        )

        self.spinner.bind(
            text=self.change_group
        )

        self.add_widget(self.spinner)


        self.group_label = Label(
            text=f"現在：{self.current_group}",
            font_name="JP",
            font_size=sp(16),
            size_hint_y=0.08
        )

        self.add_widget(self.group_label)


        # 問題
        self.word_label = Label(
            text=self.current_word,
            font_name="JP",
            font_size=sp(48),
            size_hint_y=0.25
        )

        self.add_widget(self.word_label)


        # 読み
        self.yomi_label = Label(
            text="？",
            font_name="JP",
            font_size=sp(32),
            size_hint_y=0.20
        )

        self.add_widget(self.yomi_label)


        # ボタン
        buttons = BoxLayout(
            orientation="horizontal",
            spacing=dp(8),
            size_hint_y=0.15
        )


        answer_button = Button(
            text="答えを見る",
            font_name="JP",
            font_size=sp(17)
        )

        answer_button.bind(
            on_release=self.show_answer
        )


        speak_button = Button(
            text="読み上げ",
            font_name="JP",
            font_size=sp(17)
        )

        speak_button.bind(
            on_release=self.speak
        )


        next_button = Button(
            text="次の問題",
            font_name="JP",
            font_size=sp(17)
        )

        next_button.bind(
            on_release=self.next_question
        )


        buttons.add_widget(answer_button)
        buttons.add_widget(speak_button)
        buttons.add_widget(next_button)

        self.add_widget(buttons)


        self.count_label = Label(
            text=f"全 {len(KANJI_LIST)} 問",
            font_name="JP",
            font_size=sp(15),
            size_hint_y=0.08
        )

        self.add_widget(self.count_label)


    def change_group(self, spinner, text):

        self.current_group = text
        self.current_indexes = GROUPS[text]

        self.current_index = random.choice(
            self.current_indexes
        )

        self.update_question()

        self.group_label.text = (
            f"現在：{self.current_group}"
        )

        self.count_label.text = (
            f"このグループ："
            f"{len(self.current_indexes)}問"
        )


    def show_answer(self, instance):

        self.yomi_label.text = self.current_yomi


    def speak(self, instance):

        self.yomi_label.text = self.current_yomi
        self.speaker.speak(self.current_yomi)


    def next_question(self, instance):

        previous = self.current_index

        while True:

            self.current_index = random.choice(
                self.current_indexes
            )

            if self.current_index != previous:
                break

        self.update_question()


    def update_question(self):

        self.current_word = KANJI_LIST[
            self.current_index
        ][0]

        self.current_yomi = KANJI_LIST[
            self.current_index
        ][1]

        self.word_label.text = self.current_word
        self.yomi_label.text = "？"


class KanjiApp(App):

    def build(self):
        self.title = "小学5年生用漢字アプリ"
        return KanjiLayout()

    def on_stop(self):

        if self.root:
            self.root.speaker.close()


if __name__ == "__main__":
    KanjiApp().run()