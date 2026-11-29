from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from datetime import datetime


class ArtemApp(App):
    def build(self):
        self.is_running = False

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

        send = Button(text="ОТПРАВИТЬ", font_size=20)
        send.bind(on_press=self.send_message)
        layout.add_widget(send)

        self.start_button = Button(
            text="ЗАПУСТИТЬ АРТЁМ",
            font_size=20
        )
        self.start_button.bind(on_press=self.start_artem)
        layout.add_widget(self.start_button)

        return layout

    def start_artem(self, instance):
        self.is_running = not self.is_running

        if self.is_running:
            self.status.text = "АРТЁМ 2.0 запущен!"
            self.start_button.text = "ОСТАНОВИТЬ АРТЁМ"
        else:
            self.status.text = "АРТЁМ остановлен."
            self.start_button.text = "ЗАПУСТИТЬ АРТЁМ"

    def send_message(self, instance):
        message = self.message.text.strip().lower()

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
            answer = "Сейчас " + datetime.now().strftime("%H:%M")
        elif "помощь" in message:
            answer = "Я умею здороваться и отвечать на простые вопросы."
        elif "спасибо" in message:
            answer = "Всегда пожалуйста!"
        elif "пока" in message:
            answer = "До встречи!"
        else:
            answer = "Я получил твоё сообщение: " + message

        self.status.text = "АРТЁМ: " + answer
        self.message.text = ""


ArtemApp().run()
