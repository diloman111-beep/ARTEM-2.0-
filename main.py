from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from datetime import datetime


class ArtemApp(App):

    def build(self):
        self.is_running = False
        self.recognizer = None
        self.listener = None
        self.tts = None
        self.tts_listener = None
        self.tts_ready = False

        layout = BoxLayout(
            orientation="vertical",
            padding=20,
            spacing=15
        )

        layout.add_widget(Label(
            text="АРТЁМ 2.0",
            font_size=32
        ))

        self.status = Label(
            text="Привет! Я готов к работе!",
            font_size=20
        )
        layout.add_widget(self.status)

        self.message = TextInput(
            hint_text="Напиши сообщение...",
            multiline=False,
            size_hint_y=0.2
        )
        layout.add_widget(self.message)

        send = Button(
            text="ОТПРАВИТЬ",
            font_size=20
        )
        send.bind(on_press=self.send_message)
        layout.add_widget(send)

        self.voice_button = Button(
            text="🎤 ГОВОРИТЬ",
            font_size=22
        )
        self.voice_button.bind(
            on_press=self.start_listening
        )
        layout.add_widget(self.voice_button)

        self.start_button = Button(
            text="ЗАПУСТИТЬ АРТЁМ",
            font_size=20
        )
        self.start_button.bind(
            on_press=self.start_artem
        )
        layout.add_widget(self.start_button)

        return layout

    def on_start(self):
        self.init_tts()

    # =================================
    # ГОЛОСОВОЙ ДВИЖОК ANDROID
    # =================================

    def init_tts(self):
        from android.runnable import run_on_ui_thread

        app = self

        @run_on_ui_thread
        def create_tts():
            try:
                from jnius import (
                    autoclass,
                    PythonJavaClass,
                    java_method
                )

                TextToSpeech = autoclass(
                    "android.speech.tts.TextToSpeech"
                )

                PythonActivity = autoclass(
                    "org.kivy.android.PythonActivity"
                )

                activity = PythonActivity.mActivity

                class InitListener(PythonJavaClass):
                    __javainterfaces__ = [
                        "android/speech/tts/TextToSpeech$OnInitListener"
                    ]
                    __javacontext__ = "app"

                    @java_method("(I)V")
                    def onInit(self, status):
                        Clock.schedule_once(
                            lambda dt: app.on_tts_init(status),
                            0
                        )

                self.tts_listener = InitListener()

                self.tts = TextToSpeech(
                    activity,
                    self.tts_listener
                )

                self.status.text = "Подключаю голос..."

            except Exception as e:
                self.status.text = (
                    "Ошибка голосового движка: " + str(e)
                )

        create_tts()

    def on_tts_init(self, status):
        try:
            from jnius import autoclass

            TextToSpeech = autoclass(
                "android.speech.tts.TextToSpeech"
            )

            Locale = autoclass("java.util.Locale")

            if status != TextToSpeech.SUCCESS:
                self.status.text = "Не удалось запустить голос"
                return

            result = self.tts.setLanguage(
                Locale("ru", "RU")
            )

            if result == TextToSpeech.LANG_MISSING_DATA:
                self.status.text = "Не установлен русский голос"
                return

            if result == TextToSpeech.LANG_NOT_SUPPORTED:
                self.status.text = "Русский язык не поддерживается"
                return

            # Более низкая высота голоса
            self.tts.setPitch(0.85)
            self.tts.setSpeechRate(0.95)

            self.tts_ready = True

            self.status.text = (
                "АРТЁМ 2.0 готов! Голос подключён."
            )

        except Exception as e:
            self.status.text = (
                "Ошибка настройки голоса: " + str(e)
            )

    def speak(self, text):
        if not self.tts_ready or self.tts is None:
            return

        from android.runnable import run_on_ui_thread

        @run_on_ui_thread
        def say():
            try:
                from jnius import autoclass

                TextToSpeech = autoclass(
                    "android.speech.tts.TextToSpeech"
                )

                Bundle = autoclass("android.os.Bundle")

                params = Bundle()

                self.tts.speak(
                    text,
                    TextToSpeech.QUEUE_FLUSH,
                    params,
                    "artem_reply"
                )

            except Exception as e:
                Clock.schedule_once(
                    lambda dt: setattr(
                        self.status,
                        "text",
                        "Ошибка произношения: " + str(e)
                    ),
                    0
                )

        say()

    # =================================
    # ЗАПУСК И ОСТАНОВКА
    # =================================

    def start_artem(self, instance):
        self.is_running = not self.is_running

        if self.is_running:
            self.status.text = "АРТЁМ 2.0 запущен!"
            self.start_button.text = "ОСТАНОВИТЬ АРТЁМ"
            self.speak("Артём два точка ноль запущен. Я готов.")
        else:
            self.status.text = "АРТЁМ остановлен."
            self.start_button.text = "ЗАПУСТИТЬ АРТЁМ"
            self.speak("Работа остановлена.")

    # =================================
    # РАСПОЗНАВАНИЕ РЕЧИ
    # =================================

    def start_listening(self, instance):

        if not self.is_running:
            self.status.text = "Сначала запусти Артёма!"
            return

        try:
            from android.permissions import (
                Permission,
                request_permissions,
                check_permission
            )

            if not check_permission(Permission.RECORD_AUDIO):
                self.status.text = "Запрашиваю доступ к микрофону..."

                request_permissions(
                    [Permission.RECORD_AUDIO],
                    self.permission_result
                )
                return

            self.create_recognizer()

        except Exception as e:
            self.status.text = "Ошибка микрофона: " + str(e)

    def permission_result(self, permissions, grants):
        if grants and grants[0]:
            Clock.schedule_once(
                lambda dt: self.create_recognizer(),
                0
            )
        else:
            self.status.text = "Нет разрешения на микрофон!"

    def create_recognizer(self):
        from android.runnable import run_on_ui_thread

        app = self

        @run_on_ui_thread
        def create_on_main_thread():
            try:
                from jnius import (
                    autoclass,
                    PythonJavaClass,
                    java_method
                )

                SpeechRecognizer = autoclass(
                    "android.speech.SpeechRecognizer"
                )

                RecognizerIntent = autoclass(
                    "android.speech.RecognizerIntent"
                )

                Intent = autoclass(
                    "android.content.Intent"
                )

                PythonActivity = autoclass(
                    "org.kivy.android.PythonActivity"
                )

                activity = PythonActivity.mActivity

                if not SpeechRecognizer.isRecognitionAvailable(activity):
                    self.status.text = (
                        "Распознавание речи недоступно!"
                    )
                    return

                if self.recognizer is not None:
                    self.recognizer.destroy()
                    self.recognizer = None

                class Listener(PythonJavaClass):
                    __javainterfaces__ = [
                        "android/speech/RecognitionListener"
                    ]
                    __javacontext__ = "app"

                    @java_method("(Landroid/os/Bundle;)V")
                    def onReadyForSpeech(self, params):
                        Clock.schedule_once(
                            lambda dt: setattr(
                                app.status,
                                "text",
                                "Слушаю тебя..."
                            ),
                            0
                        )

                    @java_method("()V")
                    def onBeginningOfSpeech(self):
                        pass

                    @java_method("(F)V")
                    def onRmsChanged(self, rms):
                        pass

                    @java_method("([B)V")
                    def onBufferReceived(self, buffer):
                        pass

                    @java_method("()V")
                    def onEndOfSpeech(self):
                        pass

                    @java_method("(I)V")
                    def onError(self, error):
                        messages = {
                            1: "Тайм-аут сети",
                            2: "Нет подключения к сети",
                            3: "Ошибка записи звука",
                            4: "Ошибка сервера распознавания",
                            5: "Ошибка клиента распознавания",
                            6: "Время ожидания голоса истекло",
                            7: "Речь не распознана",
                            8: "Распознаватель занят",
                            9: "Нет разрешения на микрофон",
                            10: "Слишком много запросов",
                            11: "Служба распознавания отключена",
                            12: "Язык не поддерживается",
                            13: "Русский язык недоступен"
                        }

                        message = messages.get(
                            int(error),
                            "Неизвестная ошибка"
                        )

                        Clock.schedule_once(
                            lambda dt: setattr(
                                app.status,
                                "text",
                                "Ошибка Android "
                                + str(error) + ": " + message
                            ),
                            0
                        )

                    @java_method("(Landroid/os/Bundle;)V")
                    def onResults(self, results):
                        matches = results.getStringArrayList(
                            SpeechRecognizer.RESULTS_RECOGNITION
                        )

                        if matches is not None and matches.size() > 0:
                            recognized = str(matches.get(0))

                            Clock.schedule_once(
                                lambda dt: app.voice_text(recognized),
                                0
                            )

                    @java_method("(Landroid/os/Bundle;)V")
                    def onPartialResults(self, results):
                        pass

                    @java_method("(ILandroid/os/Bundle;)V")
                    def onEvent(self, event_type, params):
                        pass

                self.listener = Listener()

                self.recognizer = (
                    SpeechRecognizer.createSpeechRecognizer(activity)
                )

                self.recognizer.setRecognitionListener(
                    self.listener
                )

                intent = Intent(
                    RecognizerIntent.ACTION_RECOGNIZE_SPEECH
                )

                intent.putExtra(
                    RecognizerIntent.EXTRA_LANGUAGE_MODEL,
                    RecognizerIntent.LANGUAGE_MODEL_FREE_FORM
                )

                intent.putExtra(
                    RecognizerIntent.EXTRA_LANGUAGE,
                    "ru-RU"
                )

                intent.putExtra(
                    RecognizerIntent.EXTRA_PARTIAL_RESULTS,
                    False
                )

                self.status.text = "Запускаю микрофон..."

                self.recognizer.startListening(intent)

            except Exception as e:
                Clock.schedule_once(
                    lambda dt: setattr(
                        self.status,
                        "text",
                        "Ошибка распознавания: " + str(e)
                    ),
                    0
                )

        create_on_main_thread()

    # =================================
    # ПОЛУЧЕНИЕ РАСПОЗНАННОЙ РЕЧИ
    # =================================

    def voice_text(self, recognized):
        self.message.text = recognized
        self.status.text = "Ты сказал: " + recognized
        self.send_message(None)

    # =================================
    # ОБРАБОТКА СООБЩЕНИЙ
    # =================================

    def send_message(self, instance):

        original = self.message.text.strip()
        message = original.lower()

        if not message:
            self.status.text = "Напиши сообщение!"
            return

        if not self.is_running:
            self.status.text = "Сначала запусти Артёма!"
            return

        if "привет" in message:
            answer = "Привет! Рад тебя видеть!"

        elif "как дела" in message:
            answer = "У меня всё отлично! Готов помогать."

        elif "как тебя зовут" in message:
            answer = "Меня зовут Артём 2.0."

        elif "время" in message:
            answer = (
                "Сейчас "
                + datetime.now().strftime("%H:%M")
            )

        elif "помощь" in message:
            answer = (
                "Я умею здороваться и отвечать "
                "на простые вопросы."
            )

        elif "спасибо" in message:
            answer = "Всегда пожалуйста!"

        elif "пока" in message:
            answer = "До встречи!"

        else:
            answer = "Я получил твоё сообщение: " + original

        self.status.text = "АРТЁМ: " + answer
        self.message.text = ""

        # Произносим каждый ответ
        self.speak(answer)

    # =================================
    # ЗАВЕРШЕНИЕ ПРИЛОЖЕНИЯ
    # =================================

    def on_stop(self):

        if self.recognizer is not None:
            try:
                self.recognizer.destroy()
                self.recognizer = None
            except Exception:
                pass

        if self.tts is not None:
            try:
                self.tts.stop()
                self.tts.shutdown()
                self.tts = None
                self.tts_ready = False
            except Exception:
                pass


ArtemApp().run()
